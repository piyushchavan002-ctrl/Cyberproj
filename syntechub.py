import socket
import threading
import logging
from queue import Queue

# Configure logging
logging.basicConfig(
    filename="scan_results.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

# Queue for ports
port_queue = Queue()

# Store results
results = []


def scan_port(host, port, timeout=1):
    """
    Scan a single TCP port.
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)

        result = sock.connect_ex((host, port))

        if result == 0:
            status = "OPEN"
        else:
            status = "CLOSED"

        sock.close()

    except socket.timeout:
        status = "TIMEOUT"

    except socket.gaierror:
        status = "HOSTNAME ERROR"

    except Exception as e:
        status = f"ERROR: {e}"

    output = f"Port {port}: {status}"
    print(output)
    logging.info(output)
    results.append(output)


def worker(host):
    """
    Worker thread that processes ports from queue.
    """
    while not port_queue.empty():
        port = port_queue.get()
        scan_port(host, port)
        port_queue.task_done()


def threaded_scan(host, start_port, end_port, num_threads=100):
    """
    Scan a range of ports using threads.
    """
    print(f"\nScanning {host} from port {start_port} to {end_port}\n")

    # Add ports to queue
    for port in range(start_port, end_port + 1):
        port_queue.put(port)

    threads = []

    for _ in range(num_threads):
        t = threading.Thread(target=worker, args=(host,))
        t.daemon = True
        t.start()
        threads.append(t)

    port_queue.join()

    print("\nScan Completed!")
    print(f"Results saved in scan_results.log")


def single_port_scan(host, port):
    """
    Scan one specific port.
    """
    print(f"\nScanning {host}:{port}\n")
    scan_port(host, port)


def main():
    print("=" * 50)
    print("TCP PORT SCANNER")
    print("=" * 50)

    host = input("Enter host/IP: ").strip()

    print("\n1. Scan single port")
    print("2. Scan range of ports")

    choice = input("Select option (1/2): ")

    if choice == "1":
        port = int(input("Enter port number: "))
        single_port_scan(host, port)

    elif choice == "2":
        start_port = int(input("Start port: "))
        end_port = int(input("End port: "))
        threaded_scan(host, start_port, end_port)

    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()