import threading, socket, json, time, logging
from queue import Queue

# Each router will open a TCP server socket to simulate IPC.
class RouterThread(threading.Thread):
    def __init__(self, name, port, neighbors, logq):
        super().__init__(daemon=True)
        self.name = name
        self.port = port
        self.neighbors = neighbors  # list of (neighbor_name, neighbor_port)
        self.logq = logq
        self.running = True

    def log(self, msg):
        entry = {'router': self.name, 'time': time.time(), 'msg': msg}
        self.logq.put(entry)
        print(f"[{self.name}] {msg}")

    def run(self):
        # start a simple server
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind(('127.0.0.1', self.port))
        except Exception as e:
            self.log(f"bind failed on {self.port}: {e}")
            return
        server.listen(5)
        self.log(f"listening on {self.port} with neighbors {self.neighbors}")
        # spawn a thread to accept connections
        threading.Thread(target=self._accept_loop, args=(server,), daemon=True).start()
        # periodic hello sender
        while self.running:
            self.send_hello_to_neighbors()
            time.sleep(2)

    def _accept_loop(self, server):
        while self.running:
            try:
                conn, addr = server.accept()
                data = conn.recv(4096)
                try:
                    msg = json.loads(data.decode())
                except:
                    msg = {'raw': data.decode('utf-8', 'ignore')}
                self.log(f"received from {addr}: {msg}")
                conn.close()
            except Exception as e:
                # server socket closed or interrupted
                break

    def send_hello_to_neighbors(self):
        msg = json.dumps({'type':'hello','from':self.name, 'ts': time.time()}).encode()
        for n, port in self.neighbors:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.8)
                s.connect(('127.0.0.1', port))
                s.send(msg)
                s.close()
                self.log(f"sent hello to {n}:{port}")
            except Exception as e:
                self.log(f"failed to send to {n}:{port} -> {e}")

    def stop(self):
        self.running = False
