from sqlalchemy.future import select
from auth import gerar_hash, gerar_token, verificar_senha
from models import Usuario

async def cadastrar_usuario(usuario, db):
    result = await db.execute(select(Usuario).where(Usuario.email == usuario.email))
    existente = result.scalar_one_or_none()

    if existente:
        return {"erro": "Usuário já existe"}

    novo = Usuario(
        nome=usuario.nome,
        email=usuario.email,
        senha=gerar_hash(usuario.senha)
    )

    db.add(novo)
    await db.commit()

    return {"status": "criado", "email": usuario.email}


async def login_usuario(login, db):
    result = await db.execute(select(Usuario).where(Usuario.email == login.email))
    user = result.scalar_one_or_none()

    if not user:
        return {"erro": "Usuário não encontrado"}

    if not verificar_senha(login.senha, user.senha):
        return {"erro": "Senha incorreta"}

    token = gerar_token(login.email)
    return {"token": token, "email": login.email}
