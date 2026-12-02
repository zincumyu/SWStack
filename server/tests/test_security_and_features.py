"""Security hardening, concurrency, and new Q&A feature tests."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import create_app


def test_security_headers_present(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"


def test_sqlite_foreign_keys_enabled(client: TestClient) -> None:
    with client.app.state.session_factory() as db:
        fk = db.execute(text("PRAGMA foreign_keys")).scalar()
        assert fk == 1


def test_production_env_disables_demo_passwords_and_docs(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("SWSTACK_ENV", "production")
    monkeypatch.delenv("SWSTACK_SEED_DEMO_ACCOUNTS", raising=False)
    monkeypatch.delenv("SWSTACK_ENABLE_DOCS", raising=False)
    monkeypatch.delenv("SWSTACK_COOKIE_SECURE", raising=False)

    app = create_app(f"sqlite:///{(tmp_path / 'prod.db').as_posix()}")
    assert app.state.settings.cookie_secure is True
    assert app.state.settings.seed_demo_accounts is False
    assert app.state.settings.docs_enabled is False

    with TestClient(app) as prod_client:
        assert prod_client.get("/docs").status_code == 404
        assert prod_client.get("/openapi.json").status_code == 404
        resp = prod_client.post(
            "/api/auth/login",
            json={"email": "admin@swstack.dev", "password": "admin123"},
        )
        assert resp.status_code == 401


def test_login_rate_limiting_and_reset(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("SWSTACK_LOGIN_RATE_LIMIT", "3")
    monkeypatch.setenv("SWSTACK_LOGIN_RATE_WINDOW", "60")
    app = create_app(f"sqlite:///{(tmp_path / 'ratelimit.db').as_posix()}")

    with TestClient(app) as limited_client:
        for _ in range(3):
            bad = limited_client.post(
                "/api/auth/login",
                json={"email": "student@swstack.dev", "password": "wrong"},
            )
            assert bad.status_code == 401

        blocked = limited_client.post(
            "/api/auth/login",
            json={"email": "student@swstack.dev", "password": "student123"},
        )
        assert blocked.status_code == 429
        assert int(blocked.headers["Retry-After"]) >= 1


def test_input_length_bounds_reject_oversized_payloads(
    client: TestClient, login
) -> None:
    login(client)
    resp = client.post(
        "/api/questions",
        json={
            "title": "a" * 201,
            "body": "这是一个合法长度的问题正文内容，用于测试标题上限。",
            "tags": ["vue3"],
        },
    )
    assert resp.status_code == 422


def test_logout_all_revokes_multiple_sessions(client: TestClient, login) -> None:
    login(client)
    with TestClient(client.app) as second_client:
        login(second_client)
        assert second_client.get("/api/session/me").status_code == 200

        res = client.post("/api/auth/logout-all")
        assert res.status_code == 200
        assert res.json()["revoked"] >= 2

        assert client.get("/api/session/me").status_code == 401
        assert second_client.get("/api/session/me").status_code == 401


def test_accept_answer_comments_and_bookmarks_flow(client: TestClient, login) -> None:
    login(client, email="student@swstack.dev", password="student123")
    created = client.post(
        "/api/questions",
        json={
            "title": "如何在 FastAPI 中优雅管理 SQLite 事务",
            "body": "想了解在 FastAPI 同步路由里使用 SQLAlchemy 2.0 管理事务的最佳实践。",
            "tags": ["fastapi", "sqlite-upsert-demo"],
        },
    )
    assert created.status_code == 200
    question_id = created.json()["id"]

    # Repeated custom tag creation works idempotently.
    second_q = client.post(
        "/api/questions",
        json={
            "title": "再次使用自定义标签验证无唯一约束冲突",
            "body": "再次提交相同自定义标签，确认不会触发 SQLite 唯一索引错误。",
            "tags": ["sqlite-upsert-demo"],
        },
    )
    assert second_q.status_code == 200

    # Admin answers student's question.
    with TestClient(client.app) as admin_client:
        login(admin_client, email="admin@swstack.dev", password="admin123")
        ans = admin_client.post(
            f"/api/questions/{question_id}/answers",
            json={"body": "建议使用依赖注入提供 Session，并在写入路由中使用原子 UPSERT 语句。"},
        )
        assert ans.status_code == 200
        answer_id = ans.json()["id"]

        # Question author accepts the answer.
        accepted = client.post(f"/api/answers/{answer_id}/accept")
        assert accepted.status_code == 200
        assert accepted.json() == {
            "answerId": answer_id,
            "accepted": True,
            "hasAcceptedAnswer": True,
        }

        # Admin receives an answer_accepted notification.
        notifs = admin_client.get("/api/notifications").json()["items"]
        assert any(item["type"] == "answer_accepted" for item in notifs)

        # Comments on both question and answer work and validate length.
        short_comment = client.post(
            f"/api/questions/{question_id}/comments",
            json={"body": "太短"},
        )
        assert short_comment.status_code == 422

        q_comment = client.post(
            f"/api/questions/{question_id}/comments",
            json={"body": "补充一下：我们使用的是 SQLite 3.45"},
        )
        assert q_comment.status_code == 200
        assert "SQLite 3.45" in q_comment.json()["body"]

        a_comment = client.post(
            f"/api/answers/{answer_id}/comments",
            json={"body": "非常清晰的解答，已经应用到项目中！"},
        )
        assert a_comment.status_code == 200
        assert "非常清晰" in a_comment.json()["body"]

        # Bookmarks list returns the saved question and supports idempotent writes.
        assert client.post(
            f"/api/questions/{question_id}/bookmark", json={"bookmarked": True}
        ).status_code == 200
        assert client.post(
            f"/api/questions/{question_id}/bookmark", json={"bookmarked": True}
        ).status_code == 200
        bookmarks = client.get("/api/me/bookmarks").json()
        assert any(item["id"] == question_id for item in bookmarks["items"])


def test_seeded_notifications_avoid_unimplemented_project_links(
    client: TestClient, login
) -> None:
    login(client)
    items = client.get("/api/notifications").json()["items"]
    assert len(items) == 3
    assert all(not item["link"].startswith("/projects") and not item["link"].startswith("/my/projects") for item in items)
