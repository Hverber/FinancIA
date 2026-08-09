from models import Transacao, Usuario
from sqlalchemy.future import select

async def registrar_transacao(email, tx, db):
    result = await db.execute(select(Usuario).where(Usuario.email == email))
    usuario = result.scalar_one_or_none()

    if not usuario:
        return {"erro": "Usuário não existe"}

    nova = Transacao(
        valor=tx["valor"],
        tipo=tx["tipo"],
        categoria=tx["categoria"],
        descricao=tx["descricao"],
        usuario_id=usuario.id
    )

    db.add(nova)
    await db.commit()

    return {"status": "registrado"}


async def listar_transacoes(email, db):
    result = await db.execute(select(Usuario).where(Usuario.email == email))
    usuario = result.scalar_one_or_none()

    if not usuario:
        return []

    result = await db.execute(
        select(Transacao).where(Transacao.usuario_id == usuario.id)
    )
    transacoes = result.scalars().all()
    return [
        {
            "id": t.id,
            "valor": t.valor,
            "tipo": t.tipo,
            "categoria": t.categoria,
            "descricao": t.descricao,
        }
        for t in transacoes
    ]
