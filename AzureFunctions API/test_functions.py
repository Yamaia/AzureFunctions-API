import json
import pytest
import azure.functions as func

# Importa as funções do app
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


def make_request(method: str, body: dict = None, route_params: dict = None) -> func.HttpRequest:
    """Helper para criar HttpRequest de teste."""
    return func.HttpRequest(
        method=method,
        url=f"http://localhost/api/produtos",
        body=json.dumps(body).encode() if body else b"",
        headers={"Content-Type": "application/json"},
        params={},
        route_params=route_params or {},
    )


class TestProdutosHandler:

    def test_get_lista_produtos(self):
        """GET /api/produtos deve retornar lista de produtos."""
        from function_app import produtos_handler
        req = make_request("GET")
        resp = produtos_handler(req)

        assert resp.status_code == 200
        data = json.loads(resp.get_body())
        assert "produtos" in data
        assert data["total"] == len(data["produtos"])
        assert len(data["produtos"]) > 0

    def test_post_cria_produto_valido(self):
        """POST /api/produtos com dados válidos deve retornar 201."""
        from function_app import produtos_handler
        req = make_request("POST", body={"nome": "Monitor", "preco": 1200.00, "estoque": 5})
        resp = produtos_handler(req)

        assert resp.status_code == 201
        data = json.loads(resp.get_body())
        assert data["nome"] == "Monitor"
        assert data["preco"] == 1200.00
        assert "criadoEm" in data

    def test_post_produto_sem_nome_retorna_422(self):
        """POST sem 'nome' deve retornar 422."""
        from function_app import produtos_handler
        req = make_request("POST", body={"preco": 500.00})
        resp = produtos_handler(req)

        assert resp.status_code == 422
        data = json.loads(resp.get_body())
        assert "erro" in data

    def test_post_produto_sem_preco_retorna_422(self):
        """POST sem 'preco' deve retornar 422."""
        from function_app import produtos_handler
        req = make_request("POST", body={"nome": "Teclado"})
        resp = produtos_handler(req)

        assert resp.status_code == 422

    def test_post_body_invalido_retorna_400(self):
        """POST com body não-JSON deve retornar 400."""
        from function_app import produtos_handler
        req = func.HttpRequest(
            method="POST",
            url="http://localhost/api/produtos",
            body=b"isso nao e json {{{",
            headers={"Content-Type": "application/json"},
            params={},
        )
        resp = produtos_handler(req)
        assert resp.status_code == 400


class TestProdutoPorId:

    def test_get_produto_por_id(self):
        """GET /api/produtos/{id} deve retornar o produto."""
        from function_app import produto_por_id
        req = make_request("GET", route_params={"id": "1"})
        resp = produto_por_id(req)

        assert resp.status_code == 200
        data = json.loads(resp.get_body())
        assert data["id"] == "1"

    def test_put_atualiza_produto(self):
        """PUT /api/produtos/{id} deve retornar produto atualizado."""
        from function_app import produto_por_id
        req = make_request("PUT", body={"nome": "Notebook Pro", "preco": 4500.00}, route_params={"id": "1"})
        resp = produto_por_id(req)

        assert resp.status_code == 200
        data = json.loads(resp.get_body())
        assert data["nome"] == "Notebook Pro"
        assert "atualizadoEm" in data

    def test_delete_produto(self):
        """DELETE /api/produtos/{id} deve retornar 204."""
        from function_app import produto_por_id
        req = make_request("DELETE", route_params={"id": "1"})
        resp = produto_por_id(req)

        assert resp.status_code == 204
