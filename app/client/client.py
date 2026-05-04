import argparse


def parsear_argumentos():
    parser = argparse.ArgumentParser(description="Cliente gestor de gastos compartidos")
    parser.add_argument("--host","-h", default="::1", help="Host del servidor, por default: ::1 = localhost en IPv6)")
    parser.add_argument("--port","-p", type=int, default=8888, help="Puerto del servidor, por default: 8888)")
    parser.add_argument("--usuario","-u", required=True, help="Tu nombre de usuario")
    return parser.parse_args()