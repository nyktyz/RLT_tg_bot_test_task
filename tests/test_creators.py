import pytest
from uuid import uuid4
from httpx import AsyncClient

from sdvor_agent_test_task.creators.schemas import (
    Creator,
    CreatorWithId,
    GetCreatorsResponse,
    PostCreateCreators,
    PostCreateCreatorsResponse,
    PatchChangeCreator,
    PatchChangeCreatorResponse,
    DeleteCreators,
)


class TestCreatorsEndpoints:

    @pytest.mark.asyncio
    async def test_get_creators_empty(self, async_client: AsyncClient):
        response = await async_client.get("/creators/")
        assert response.status_code == 200

        data = response.json()
        assert "creators" in data
        assert data["creators"] == []

    @pytest.mark.asyncio
    async def test_get_creators_with_data(self, async_client: AsyncClient, multiple_creators):
        response = await async_client.get("/creators/")
        assert response.status_code == 200

        data = response.json()
        assert "creators" in data
        assert len(data["creators"]) == 3

        for creator in data["creators"]:
            assert "id" in creator
            assert "name" in creator
            assert isinstance(creator["name"], str)

    @pytest.mark.asyncio
    async def test_get_creator_by_id_success(self, async_client: AsyncClient, sample_creator):
        response = await async_client.get(f"/creators/get_creator_by_id/{sample_creator.id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == str(sample_creator.id)
        assert data["name"] == sample_creator.name

    @pytest.mark.asyncio
    async def test_get_creator_by_id_not_found(self, async_client: AsyncClient):
        random_id = uuid4()
        response = await async_client.get(f"/creators/get_creator_by_id/{random_id}")
        assert response.status_code == 404  # Not Found

        data = response.json()
        assert "detail" in data
        assert f"Creator with id {random_id} not found" in data["detail"]

    @pytest.mark.asyncio
    async def test_create_creators_success(self, async_client: AsyncClient):
        creators_data = PostCreateCreators(
            creators=[
                Creator(name="Creator 1"),
                Creator(name="Creator 2"),
                Creator(name="Creator 3")
            ]
        )

        response = await async_client.post("/creators/create", json=creators_data.model_dump())
        assert response.status_code == 200

        data = response.json()
        assert "creators" in data
        assert len(data["creators"]) == 3

        for creator in data["creators"]:
            assert "id" in creator
            assert "name" in creator
            assert creator["name"] in ["Creator 1", "Creator 2", "Creator 3"]

    @pytest.mark.asyncio
    async def test_create_creators_empty_list(self, async_client: AsyncClient):
        creators_data = PostCreateCreators(creators=[])

        response = await async_client.post("/creators/create", json=creators_data.model_dump())
        assert response.status_code == 200

        data = response.json()
        assert "creators" in data
        assert data["creators"] == []

    @pytest.mark.asyncio
    async def test_change_creator_success(self, async_client: AsyncClient, sample_creator):
        update_data = PatchChangeCreator(
            creator_params=Creator(name="Updated Creator Name")
        )

        response = await async_client.patch(
            f"/creators/{sample_creator.id}/change",
            json=update_data.model_dump()
        )
        assert response.status_code == 200

        data = response.json()
        assert "creator" in data
        assert data["creator"]["id"] == str(sample_creator.id)
        assert data["creator"]["name"] == "Updated Creator Name"

    @pytest.mark.asyncio
    async def test_change_creator_not_found(self, async_client: AsyncClient):
        random_id = uuid4()
        update_data = PatchChangeCreator(
            creator_params=Creator(name="Updated Name")
        )

        response = await async_client.patch(
            f"/creators/{random_id}/change",
            json=update_data.model_dump()
        )
        assert response.status_code == 404  # Not Found

        data = response.json()
        assert "detail" in data
        assert f"Creator with id {random_id} not found" in data["detail"]

    @pytest.mark.asyncio
    async def test_delete_creators_success(self, async_client: AsyncClient, multiple_creators):
        creator_ids = [creator.id for creator in multiple_creators]
        delete_data = DeleteCreators(creators_ids=creator_ids)

        import json
        response = await async_client.request(
            "DELETE",
            "/creators/delete",
            json=json.loads(delete_data.model_dump_json())
        )
        assert response.status_code == 200

        get_response = await async_client.get("/creators/")
        get_data = get_response.json()
        assert len(get_data["creators"]) == 0

    @pytest.mark.asyncio
    async def test_delete_creators_partial(self, async_client: AsyncClient, multiple_creators):
        creator_ids_to_delete = [creator.id for creator in multiple_creators[:2]]
        delete_data = DeleteCreators(creators_ids=creator_ids_to_delete)

        import json
        response = await async_client.request(
            "DELETE",
            "/creators/delete",
            json=json.loads(delete_data.model_dump_json())
        )
        assert response.status_code == 200

        get_response = await async_client.get("/creators/")
        get_data = get_response.json()
        assert len(get_data["creators"]) == 1
        assert get_data["creators"][0]["name"] == "Test Creator 3"

    @pytest.mark.asyncio
    async def test_delete_creators_empty_list(self, async_client: AsyncClient):
        delete_data = DeleteCreators(creators_ids=[])

        response = await async_client.request(
            "DELETE",
            "/creators/delete",
            json=delete_data.model_dump()
        )
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_end_to_end_workflow(self, async_client: AsyncClient):
        """Test complete CRUD workflow"""
        # 1. Create creators
        creators_data = PostCreateCreators(
            creators=[
                Creator(name="Workflow Creator 1"),
                Creator(name="Workflow Creator 2")
            ]
        )
        create_response = await async_client.post("/creators/create", json=creators_data.model_dump())
        assert create_response.status_code == 200
        created_data = create_response.json()

        # 2. Get all creators
        get_response = await async_client.get("/creators/")
        assert get_response.status_code == 200
        get_data = get_response.json()
        assert len(get_data["creators"]) == 2

        # 3. Get specific creator
        creator_id = created_data["creators"][0]["id"]
        get_single_response = await async_client.get(f"/creators/get_creator_by_id/{creator_id}")
        assert get_single_response.status_code == 200

        # 4. Update creator
        update_data = PatchChangeCreator(
            creator_params=Creator(name="Updated Workflow Creator")
        )
        update_response = await async_client.patch(
            f"/creators/{creator_id}/change",
            json=update_data.model_dump()
        )
        assert update_response.status_code == 200

        # 5. Delete creators
        creator_ids = [creator["id"] for creator in created_data["creators"]]
        from uuid import UUID
        creator_ids = [UUID(cid) for cid in creator_ids]
        delete_data = DeleteCreators(creators_ids=creator_ids)
        import json
        delete_response = await async_client.request(
            "DELETE",
            "/creators/delete",
            json=json.loads(delete_data.model_dump_json())
        )
        assert delete_response.status_code == 200

        final_get_response = await async_client.get("/creators/")
        final_data = final_get_response.json()
        assert len(final_data["creators"]) == 0