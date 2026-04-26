import socket

IP_ASCULTARE = '127.0.0.1'
PORT_ASCULTARE = 9999
DIM_BUFFER = 1024

sesiuni_active = {}
baza_date_mesaje = {}
contor_id = 1

srv_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
srv_socket.bind((IP_ASCULTARE, PORT_ASCULTARE))

print("--- SERVER UDP ACTIV ---")
print(f"Ascultare pe: {IP_ASCULTARE}:{PORT_ASCULTARE}")
print("------------------------")

while True:
    try:
        raw_msg, adr_client = srv_socket.recvfrom(DIM_BUFFER)
        text_primit = raw_msg.decode('utf-8').strip()

        elemente = text_primit.split(' ', 1)
        instructiune = elemente[0].upper()
        parametri = elemente[1] if len(elemente) > 1 else ''

        print(f"[LOG] {adr_client} a trimis: {instructiune}")

        output = ""

        if instructiune == 'CONNECT':
            if adr_client in sesiuni_active:
                output = "EROARE: Conexiunea este deja activa."
            else:
                sesiuni_active[adr_client] = True
                output = f"OK: Autentificat. Clienti online: {len(sesiuni_active)}"

        elif instructiune == 'DISCONNECT':
            if adr_client in sesiuni_active:
                del sesiuni_active[adr_client]
                output = "OK: Te-ai deconectat cu succes."
            else:
                output = "EROARE: Nu ai o sesiune activa."

        elif instructiune == 'PUBLISH':
            if adr_client not in sesiuni_active:
                output = "EROARE: Acces interzis. Conecteaza-te intai."
            elif not parametri:
                output = "EROARE: Mesajul nu are continut."
            else:
                baza_date_mesaje[contor_id] = {'msg': parametri, 'user': adr_client}
                output = f"OK: Mesaj salvat cu ID {contor_id}"
                contor_id += 1

        elif instructiune == 'DELETE':
            if adr_client not in sesiuni_active:
                output = "EROARE: Trebuie sa fii logat."
            elif not parametri.isdigit():
                output = "EROARE: ID invalid."
            else:
                target_id = int(parametri)
                if target_id not in baza_date_mesaje:
                    output = f"EROARE: ID {target_id} inexistent."
                elif baza_date_mesaje[target_id]['user'] != adr_client:
                    output = "EROARE: Nu poti sterge mesajele altora."
                else:
                    del baza_date_mesaje[target_id]
                    output = "OK: Mesajul a fost eliminat."

        elif instructiune == 'LIST':
            if adr_client not in sesiuni_active:
                output = "EROARE: Conecteaza-te pentru a vedea lista."
            elif not baza_date_mesaje:
                output = "OK: Momentan nu sunt mesaje de afisat."
            else:
                lista = [f"ID {k}: {v['msg']}" for k, v in baza_date_mesaje.items()]
                output = "OK:\n" + "\n".join(lista)

        else:
            output = f"EROARE: Instructiunea '{instructiune}' este necunoscuta."

        srv_socket.sendto(output.encode('utf-8'), adr_client)

    except KeyboardInterrupt:
        print("\nInchidere server...")
        break
    except Exception as err:
        print(f"[ALERTA] Eroare: {err}")

srv_socket.close()