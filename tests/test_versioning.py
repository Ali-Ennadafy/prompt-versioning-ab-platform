
def test_create_new_version(client):

    template = client.post(
        "/templates/",
        json={
            "name": "Support",
            "description": "Test",
            "initial_prompt_text": "Hello {name}",
            "author": "Ali",
            "commit_message": "Version 1"
        }
    )

    template_id = template.json()["id"]

    response = client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Hello {name}, welcome!",
            "author": "Ali",
            "commit_message": "Version 2"
        }
    )

    assert response.status_code == 201
    assert response.json()["version_number"] == 2


def test_version_history(client):

    template = client.post(
        "/templates/",
        json={
            "name": "History Test",
            "description": "Test",
            "initial_prompt_text": "Hello",
            "author": "Ali",
            "commit_message": "V1"
        }
    )

    template_id = template.json()["id"]

    client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Hello World",
            "author": "Ali",
            "commit_message": "V2"
        }
    )

    response = client.get(
        f"/templates/{template_id}/versions/"
    )
    
    print(response.json())

    assert response.status_code == 200
    assert len(response.json()) == 2

    assert response.json()[0]["version_number"] == 1
    assert response.json()[1]["version_number"] == 2

    assert response.json()[0]["prompt_text"] == "Hello"

def test_create_multiple_versions_increment_numbers(client):

    template = client.post(
        "/templates/",
        json={
            "name": "Sequential Test",
            "description": "Test version numbering",
            "initial_prompt_text": "Hello",
            "author": "Ali",
            "commit_message": "Version 1"
        }
    )

    template_id = template.json()["id"]

    # Create Version 2
    response_v2 = client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Hello World",
            "author": "Ali",
            "commit_message": "Version 2"
        }
    )

    # Create Version 3
    response_v3 = client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Hello World Again",
            "author": "Ali",
            "commit_message": "Version 3"
        }
    )

    assert response_v2.status_code == 201
    assert response_v3.status_code == 201

    assert response_v2.json()["version_number"] == 2
    assert response_v3.json()["version_number"] == 3
    
def test_version_history_missing_template(client):

    response = client.get(
        "/templates/9999/versions/"
    )

    assert response.status_code == 404


def test_old_version_remains_unchanged_after_new_version(client):

    template = client.post(
        "/templates/",
        json={
            "name": "Immutability Test",
            "description": "Test old version protection",
            "initial_prompt_text": "Original prompt",
            "author": "Ali",
            "commit_message": "Version 1"
        }
    )

    template_id = template.json()["id"]

    # Create Version 2
    client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Updated prompt",
            "author": "Ali",
            "commit_message": "Version 2"
        }
    )

    # Retrieve version history
    response = client.get(
        f"/templates/{template_id}/versions/"
    )

    assert response.status_code == 200

    versions = response.json()

    # Version 1 must remain unchanged
    assert versions[0]["version_number"] == 1
    assert versions[0]["prompt_text"] == "Original prompt"

    # Version 2 must contain the new prompt
    assert versions[1]["version_number"] == 2
    assert versions[1]["prompt_text"] == "Updated prompt"



def test_locked_version_cannot_be_modified_and_history_remains_intact(
    client,
    db_session
):
    from app import models

    # 1. Create a template (Version 1)
    response = client.post(
        "/templates/",
        json={
            "name": "REC-01 Test",
            "description": "Testing version locking",
            "initial_prompt_text": "Original prompt V1",
            "author": "Test User",
            "commit_message": "Initial version"
        }
    )

    assert response.status_code == 201

    template_id = response.json()["id"]

    # 2. Create Version 2
    response = client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Updated prompt V2",
            "author": "Test User",
            "commit_message": "Second version"
        }
    )

    assert response.status_code == 201

    # 3. Create Version 3
    response = client.post(
        f"/templates/{template_id}/versions/",
        json={
            "prompt_text": "Final prompt V3",
            "author": "Test User",
            "commit_message": "Third version"
        }
    )

    assert response.status_code == 201

    # 4. Lock Version 2 in the test database
    version_2 = db_session.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id,
        models.PromptVersion.version_number == 2
    ).first()

    version_2.is_locked = True
    db_session.commit()

    original_text = version_2.prompt_text

    # 5. Attempt to modify the locked version
    response = client.patch(
        f"/templates/{template_id}/versions/2"
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This version is locked and cannot be modified."
    )

    # 6. Verify version history remains intact
    response = client.get(
        f"/templates/{template_id}/versions/"
    )

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 3
    assert [v["version_number"] for v in history] == [1, 2, 3]

    assert history[1]["prompt_text"] == original_text
    assert history[1]["is_locked"] is True