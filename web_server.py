import socket
import threading
# import time
from urllib.parse import unquote
from pathlib import Path

HOST = "127.0.0.1"
PORT = 80

DOCUMENT_ROOT = Path("www").resolve()


def handle_client(conn, addr): #addr is not used
    try:
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = conn.recv(1024)
            if not chunk:
                break
            data += chunk
        path_request = data.decode('utf-8', errors='ignore').splitlines()[0].split(" ")[1]
        
        #handle traversal attack
        request = unquote(path_request).lstrip("/")
        fp = (DOCUMENT_ROOT / request).resolve()
        
        header_status = ""
        status_code = 0
        if path_request == "/" or (str(fp).startswith(str(DOCUMENT_ROOT)) and not fp == DOCUMENT_ROOT):
            try:
                open(fp, 'rb')          
                header_status = "HTTP/1.1 200 OK\r\n\r\nContent-Type: text/html; charset=utf-8"
                status_code = 200
            except FileNotFoundError:
                header_status = "HTTP/1.1 404 Not Found\r\n\r\n"
                status_code = 404
        else:
            header_status = "HTTP/1.1 403 Forbidden\r\n\r\n"
            status_code = 403
                    
        # print(path_request)
        if status_code >= 400:
            conn.sendall(header_status.encode('utf-8'))
        else:
            conn.send(header_status.encode('utf-8'))
            with open(fp, 'rb') as file:
                conn.sendall(file.read())

    except Exception as e:
        print("error:", e)
    finally:
        conn.close()


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as web:
    web.bind((HOST, PORT))
    web.listen(2)
    web.settimeout(1)
    print("Web Server Running on PORT: 80")
    try:
        while True:
            try:
                conn, addr = web.accept()
                
                client_thread = threading.Thread(
                    target=handle_client,
                    args=(conn, addr),
                    daemon=True
                )
                client_thread.start()
            except socket.timeout:
                continue
    except KeyboardInterrupt:
        print("Shutting Down Server")
                
    
    
    