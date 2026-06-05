import azure.functions as func
import logging
import json
from datetime import datetime, timezone

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


# ─────────────────────────────────────────────
# HTTP Trigger — CRUD de Produtos
# ─────────────────────────────────────────────
@app.route(route="produtos", methods=["GET", "POST"])
def produtos_handler(req: func.HttpRequest) -> func.HttpResponse:
    """
    GET  /api/produtos        → lista todos os produtos
    POST /api/produtos        → cria um produto
    """
    logging.info(f"[HttpTrigger] produtos_handler — método: {req.method}")

    if req.method == "GET":
        # Simulação de dados (em produção: buscar do Cosmos DB / SQL)
        produtos = [
            {"id": 1, "nome": "Notebook", "preco": 3500.00, "estoque": 10},
            {"id": 2, "nome": "Mouse",    "preco":   80.00, "estoque": 50},
            {"id": 3, "nome": "Teclado",  "preco":  150.00, "estoque": 30},
        ]
        return func.HttpResponse(
            json.dumps({"produtos": produtos, "total": len(produtos)}, ensure_ascii=False),
            status_code=200,
            mimetype="application/json",
        )

    if req.method == "POST":
        try:
            body = req.get_json()
        except ValueError:
            return func.HttpResponse("Body JSON inválido.", status_code=400)

        nome  = body.get("nome")
        preco = body.get("preco")
        if not nome or preco is None:
            return func.HttpResponse(
                json.dumps({"erro": "Campos 'nome' e 'preco' são obrigatórios."}),
                status_code=422,
                mimetype="application/json",
            )

        novo = {
            "id":        99,   # em produção: gerado pelo banco
            "nome":      nome,
            "preco":     preco,
            "estoque":   body.get("estoque", 0),
            "criadoEm":  datetime.now(tz=timezone.utc).isoformat(),
        }
        logging.info(f"[HttpTrigger] Produto criado: {novo['nome']}")
        return func.HttpResponse(
            json.dumps(novo, ensure_ascii=False),
            status_code=201,
            mimetype="application/json",
        )


@app.route(route="produtos/{id}", methods=["GET", "PUT", "DELETE"])
def produto_por_id(req: func.HttpRequest) -> func.HttpResponse:
    """
    GET    /api/produtos/{id}  → detalhe
    PUT    /api/produtos/{id}  → atualizar
    DELETE /api/produtos/{id}  → remover
    """
    produto_id = req.route_params.get("id")
    logging.info(f"[HttpTrigger] produto_por_id — id={produto_id}, método={req.method}")

    if req.method == "GET":
        produto = {"id": produto_id, "nome": "Notebook", "preco": 3500.00, "estoque": 10}
        return func.HttpResponse(json.dumps(produto), mimetype="application/json")

    if req.method == "PUT":
        try:
            body = req.get_json()
        except ValueError:
            return func.HttpResponse("Body JSON inválido.", status_code=400)
        produto = {"id": produto_id, **body, "atualizadoEm": datetime.now(tz=timezone.utc).isoformat()}
        return func.HttpResponse(json.dumps(produto, ensure_ascii=False), mimetype="application/json")

    if req.method == "DELETE":
        logging.info(f"[HttpTrigger] Produto {produto_id} removido.")
        return func.HttpResponse(status_code=204)


# ─────────────────────────────────────────────
# Queue Trigger — processa mensagens da fila
# ─────────────────────────────────────────────
@app.queue_trigger(arg_name="msg", queue_name="pedidos-queue", connection="AzureWebJobsStorage")
def processar_pedido(msg: func.QueueMessage) -> None:
    """
    Acionado automaticamente quando uma mensagem é inserida na fila 'pedidos-queue'.
    Em produção: processar pagamento, atualizar estoque, enviar e-mail etc.
    """
    conteudo = msg.get_body().decode("utf-8")
    logging.info(f"[QueueTrigger] Mensagem recebida: {conteudo}")

    try:
        pedido = json.loads(conteudo)
        logging.info(f"[QueueTrigger] Processando pedido id={pedido.get('id')} — cliente={pedido.get('cliente')}")
        # TODO em produção:
        #   1. Validar estoque
        #   2. Registrar no banco
        #   3. Enviar e-mail de confirmação via SendGrid/Communication Services
        logging.info("[QueueTrigger] Pedido processado com sucesso.")
    except json.JSONDecodeError:
        logging.warning(f"[QueueTrigger] Mensagem não é JSON válido: {conteudo}")


# ─────────────────────────────────────────────
# Timer Trigger — tarefa agendada (cron)
# ─────────────────────────────────────────────
@app.timer_trigger(arg_name="timer", schedule="0 0 8 * * *", run_on_startup=False)
def relatorio_diario(timer: func.TimerRequest) -> None:
    """
    Executado todo dia às 08:00 UTC.
    Em produção: gerar relatório, enviar e-mail, limpar registros antigos etc.
    """
    agora = datetime.now(tz=timezone.utc).isoformat()
    if timer.past_due:
        logging.warning("[TimerTrigger] O timer está atrasado!")
    logging.info(f"[TimerTrigger] Relatório diário gerado em: {agora}")
    # TODO em produção:
    #   1. Consultar banco
    #   2. Gerar PDF/Excel
    #   3. Enviar por e-mail ou salvar no Blob Storage


# ─────────────────────────────────────────────
# Blob Trigger — reage a uploads no Storage
# ─────────────────────────────────────────────
@app.blob_trigger(
    arg_name="blob",
    path="uploads/{name}",
    connection="AzureWebJobsStorage",
)
def processar_arquivo(blob: func.InputStream) -> None:
    """
    Acionado quando um arquivo é inserido no container 'uploads'.
    Em produção: redimensionar imagem, extrair dados de CSV, indexar documento etc.
    """
    logging.info(f"[BlobTrigger] Arquivo recebido: {blob.name} ({blob.length} bytes)")
    conteudo = blob.read()
    logging.info(f"[BlobTrigger] Primeiros 100 bytes: {conteudo[:100]}")
    # TODO em produção:
    #   1. Verificar tipo do arquivo
    #   2. Processar (imagem → thumbnail, CSV → importar dados, PDF → extrair texto)
    #   3. Mover para container 'processados'
