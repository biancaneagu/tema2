import socket

ADDR_SERVER = '127.0.0.1'
PORT_SERVER = 9999
BUF_SIZE = 1024
WAIT_TIME = 5

sock_client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock_client.settimeout(WAIT_TIME)

status_conexiune = False


def executa_comanda(text: str) -> str:
    try:
        sock_client.sendto(text.encode('utf-8'), (ADDR_SERVER, PORT_SERVER))
        data_raw, _ = sock_client.recvfrom(BUF_SIZE)
        return data_raw.decode('utf-8')
    except socket.timeout:
        return "CRITICAL: Serverul nu a raspuns in timp util."
    except Exception as e:
        return f"CRITICAL: Eroare neprevazuta: {e}"


print("=" * 55)
print("  APLICATIE CLIENT UDP - V2")
print("=" * 55)
print("  Optiuni disponibile:")
print("    CONNECT             - Stabileste conexiunea")
print("    DISCONNECT          - Incheie sesiunea")
print("    PUBLISH <text>      - Trimite un mesaj nou")
print("    DELETE <id>         - Sterge mesajul dupa index")
print("    LIST                - Vezi toate postarile")
print("    EXIT                - Inchide programul")
print("=" * 55)

while True:
    try:
        linie_comanda = input("Comanda> ").strip()
    except (KeyboardInterrupt, EOFError):
        break

    if not linie_comanda:
        continue

    tokenuri = linie_comanda.split(' ', 1)
    cmd = tokenuri[0].upper()

    if cmd == 'EXIT':
        print("Se inchide aplicatia...")
        break

    elif cmd == 'CONNECT':
        raspuns = executa_comanda(linie_comanda)
        print(raspuns)
        if raspuns.startswith("OK"):
            status_conexiune = True

    elif cmd == 'DISCONNECT':
        raspuns = executa_comanda(linie_comanda)
        print(raspuns)
        if raspuns.startswith("OK"):
            status_conexiune = False

    elif cmd in ['PUBLISH', 'DELETE', 'LIST']:
        if not status_conexiune:
            print("AVERTISMENT: Trebuie sa te conectezi inainte de a folosi aceasta functie.")
            continue

        if cmd == 'PUBLISH' and (len(tokenuri) < 2 or not tokenuri[1]):
            print("EROARE: Lipseste continutul mesajului.")
            continue

        if cmd == 'DELETE' and (len(tokenuri) < 2 or not tokenuri[1].isdigit()):
            print("EROARE: ID-ul trebuie sa fie un numar valid.")
            continue

        print(executa_comanda(linie_comanda))

    else:
        print(f"Comanda '{cmd}' nu exista. Incearca: CONNECT, LIST sau EXIT.")

sock_client.close()