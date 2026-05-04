import argparse
import socket
import json

def parsear_argumentos():
    parser = argparse.ArgumentParser(description="Cliente gestor de gastos compartidos")
    parser.add_argument("--host", default="::1", help="Host del servidor, por default: ::1 = localhost en IPv6)")
    parser.add_argument("--port","-p", type=int, default=8888, help="Puerto del servidor, por default: 8888)")
    parser.add_argument("--usuario","-u", required=True, type=str, help="Tu nombre de usuario")
    return parser.parse_args()


def enviar_mensaje(sock: socket.socket, mensaje: dict) -> dict:
    sock.sendall(json.dumps(mensaje).encode("utf-8")) #Se elije JSON para que sea mas legible
    data = sock.recv(4096)
    return json.loads(data.decode("utf-8"))


def menu():
    print("\n--- Gestor de Gastos ---")
    print("1. Ping al servidor")
    print("0. Salir")
    return input("Elegí una opción: ").strip()


def main():
    args = parsear_argumentos()

    print(f"Inciiando sesion como '{args.usuario}")
    print(f"Conectando a {args.host}:{args.port}")

    with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as sock:
        try:
            sock.connect((args.host, args.port, 0, 0))
            print("Conectado al servidor\n")
        except ConnectionRefusedError:
            print("No se pudo conectar. Verifica que el servidor esta corriendo")
            return

        while True:
            opcion = menu()
            if opcion == "0":
                print("Adios!")
                break
            elif opcion == "1":
                respuesta = enviar_mensaje(sock, {"accion": "ping"})
                print(f"Respuesta del servidor: {respuesta}")
            else:
                print("Opción inválida")


if __name__ == "__main__":
    main()