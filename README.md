# FFBUSCADOR · Telegram Search Engine v2

Este proyecto cambia el motor web anterior por búsqueda global de mensajes de Telegram usando Telethon/MTProto. Todos los archivos están en la raíz, sin subcarpetas.

## Archivos
- `bot.py`: bot UI de BotFather.
- `telegram_search.py`: búsquedas globales MTProto.
- `make_session.py`: utilidad para iniciar sesión y generar StringSession.
- `config.py`: variables de entorno.
- `keepalive.py`: endpoint HTTP para Render.
- `requirements.txt`: dependencias.

## Variables en Render
`BOT_TOKEN`, `API_ID`, `API_HASH`, `TELEGRAM_SESSION`, `RESULT_LIMIT`.

## Crear TELEGRAM_SESSION
En un entorno Python confiable:
1. Instala dependencias: `pip install -r requirements.txt`.
2. Define `API_ID` y `API_HASH` en las variables locales (o exporta en shell).
3. Ejecuta `python make_session.py`.
4. Introduce el teléfono, código y contraseña 2FA si Telegram los solicita.
5. Copia el StringSession resultante a Render como `TELEGRAM_SESSION`.

No ejecutes el login interactivo dentro del despliegue Render; se bloquea esperando el código. Nunca subas StringSession, OTP ni credenciales al repositorio.

## Limitaciones importantes
- El motor busca mensajes globales que Telegram devuelve a la cuenta MTProto autenticada. No es un índice exhaustivo de todos los canales/grupos ni puede consultar chats privados a los que la cuenta no pertenece.
- Los enlaces de mensajes privados/grupos pueden abrirse solo para miembros con acceso.
- Telegram puede aplicar límites o FloodWait. El código respeta esperas limitadas, pero no garantiza resultados completos.
- Usa una cuenta propia y protege su sesión; una StringSession equivale a credenciales de acceso.
- La búsqueda por categoría filtra mensajes devueltos por la búsqueda global; no garantiza que Telegram tenga un endpoint de búsqueda exhaustiva para cada tipo.
