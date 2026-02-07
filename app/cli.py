import os
from typing import Optional

import requests
import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer()
console = Console()

API_URL = os.getenv("INVENTORY_API_URL", "http://127.0.0.1:8000")
REQUEST_TIMEOUT = 10

@app.command()
def list():
    """List all servers"""
    try:
        response = requests.get(f"{API_URL}/servers", timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        servers = response.json()

        table = Table(title="Inventory Servers")
        table.add_column("ID", style="cyan")
        table.add_column("Hostname", style="green")
        table.add_column("IP Address", style="magenta")
        table.add_column("State", style="yellow")

        for s in servers:
            # Handle cases where state might be missing
            state_val = s.get("state", "unknown")
            table.add_row(str(s["id"]), s["hostname"], s["ip_address"], state_val)

        console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

@app.command()
def get(server_id: int):
    """Get details of a single server by ID"""
    try:
        response = requests.get(
            f"{API_URL}/servers/{server_id}", timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 200:
            server = response.json()

            table = Table(title=f"Server Details (ID: {server_id})")
            table.add_column("Field", style="cyan", justify="right")
            table.add_column("Value", style="green")

            table.add_row("ID", str(server["id"]))
            table.add_row("Hostname", server["hostname"])
            table.add_row("IP Address", server["ip_address"])
            table.add_row("State", server.get("state", "active"))

            console.print(table)

        elif response.status_code == 404:
            console.print(f"[bold red]Error:[/bold red] Server with ID {server_id} not found.")
        else:
            console.print(
                f"[bold red]Failed ({response.status_code}):[/bold red] {response.text}"
            )

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

@app.command()
def create(
        hostname: str,
        ip: str,
        state: str = typer.Option("active", help="active, offline, or retired")
):
    """Create a new server"""
    payload = {"hostname": hostname, "ip_address": ip, "state": state}
    try:
        response = requests.post(
            f"{API_URL}/servers", json=payload, timeout=REQUEST_TIMEOUT
        )
        if response.status_code == 201:
            console.print(f"[bold green]Success![/bold green] Created server: {response.json()}")
        else:
            console.print(
                f"[bold red]Failed ({response.status_code}):[/bold red] {response.text}"
            )
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

@app.command()
def update(
        server_id: int,
        hostname: Optional[str] = typer.Option(None, help="New hostname"),
        ip: Optional[str] = typer.Option(None, help="New IP address"),
        state: Optional[str] = typer.Option(None, help="active, offline, or retired")
):
    """Update an existing server. Use --hostname or --ip or --state to specify changes."""

    # Build payload with only the fields that were provided
    payload = {}
    if hostname:
        payload["hostname"] = hostname
    if ip:
        payload["ip_address"] = ip
    if state:
        payload["state"] = state

    if not payload:
        console.print("[bold yellow]Warning:[/bold yellow] No fields provided to update.")
        return

    try:
        response = requests.put(
            f"{API_URL}/servers/{server_id}", json=payload, timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 200:
            console.print(f"[bold green]Success![/bold green] Updated server: {response.json()}")
        elif response.status_code == 404:
            console.print(f"[bold red]Error:[/bold red] Server with ID {server_id} not found.")
        else:
            console.print(
                f"[bold red]Failed ({response.status_code}):[/bold red] {response.text}"
            )

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

@app.command()
def delete(server_id: int):
    """Delete a server by ID"""
    try:
        response = requests.delete(
            f"{API_URL}/servers/{server_id}", timeout=REQUEST_TIMEOUT
        )
        if response.status_code == 204:
            console.print(f"[bold green]Success![/bold green] Server {server_id} deleted.")
        else:
            console.print(
                f"[bold red]Failed ({response.status_code}):[/bold red] {response.text}"
            )
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    app()
