import asyncio
import json
import socket
import argparse
import logging

#configuracion basica de logs, para ver que info muestra la terminal
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s — %(message)s",
    datefmt="%H:%M:%S"
)
log = logging.getLogger(__name__)


def parse_arguments():
    parser = argparse.ArgumentParser(description="Servidor de gastos compartidos")
    
    parser.add_argument("--host", default="::", help="Host IPV6, por manera default acepta IPV4 e IPV6")
    parser.add_argument("--port", type=int, default=8888, help="Configuracion del puerto (entero), por defecto el 8888")
    return parser.parse_args()

#Funcion para procesar mensajes recibidos del cliente y devolver una respuesta. POr el momento responde a un ping.
def procesar_mensaje(mensaje: dict) -> dict:
    accion = mensaje.get("accion")

    if accion == "ping":
        return {"ok": True, "msg": "pong"}
    return {"ok": False, "error": f"Acción desconocida: '{accion}'"}

#Corrutina que maneja la conexion de un cliente individual
async def manejar_cliente(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    log.info(f"Cliente conectado desde {addr}")

    try:
        while True:
            # Espera datos del cliente (hasta 4096 bytes)
            data = await reader.read(4096)

            # Si no hay datos, se cierra la conexion
            if not data:
                log.info(f"Cliente {addr} desconectado")
                break

            try:
                mensaje = json.loads(data.decode("utf-8"))
                log.info(f"Mensaje recibido de {addr}: {mensaje}")
                respuesta = procesar_mensaje(mensaje)
            except json.JSONDecodeError:
                respuesta = {"ok": False, "error": "El mensaje no es JSON válido"}
            # Envía la respuesta al cliente
            writer.write(json.dumps(respuesta).encode("utf-8"))
            await writer.drain()

    except asyncio.IncompleteReadError:
        log.info(f"Cliente {addr} cerró la conexión abruptamente")
    except Exception as e:
        log.error(f"Error con cliente {addr}: {e}")
    finally:
        writer.close()
        await writer.wait_closed()


async def main():
    args = parse_arguments()

    # Intentar IPv6 primero (con IPV6_V6ONLY=0 acepta IPv4 también)
    # Si el sistema no soporta IPv6, trata con IPv4
    try:
        sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        sock.bind((args.host, args.port))
        log.info("Usando IPv6 (también acepta IPv4)")
    except OSError:
        log.warning("IPv6 no disponible, usando IPv4")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        host_ipv4 = "0.0.0.0" if args.host == "::" else args.host
        sock.bind((host_ipv4, args.port))

    server = await asyncio.start_server(
        manejar_cliente,
        sock=sock,
    )

    addrs = [s.getsockname() for s in server.sockets]
    log.info(f"Servidor escuchando en {args.host}:{args.port}")
    log.info(f"Sockets activos: {addrs}")
    log.info("Esperando clientes... (Ctrl+C para detener)")

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Servidor detenido")