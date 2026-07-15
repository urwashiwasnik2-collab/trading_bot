import os
import click
from bot.logging_config import setup_logging
from bot.client import BinanceFuturesTestnetClient
from bot.orders import OrderManager
from bot.validators import validate_positive_float, validate_symbol

setup_logging()

@click.group(invoke_without_command=True)
@click.pass_context
def main(ctx):
    if ctx.invoked_subcommand is None:
        click.secho("=== Interactive Mode ===", fg="cyan", bold=True)
        api_key = click.prompt("Enter API Key")
        api_secret = click.prompt("Enter API Secret", hide_input=True)
        symbol = click.prompt("Symbol (e.g. BTCUSDT)", callback=validate_symbol)
        side = click.prompt("Side", type=click.Choice(['BUY', 'SELL'], case_sensitive=False)).upper()
        order_type = click.prompt("Type", type=click.Choice(['MARKET', 'LIMIT'], case_sensitive=False)).upper()
        quantity = click.prompt("Quantity", type=float)
        price = click.prompt("Price", type=float) if order_type == "LIMIT" else None
        ctx.invoke(place, api_key=api_key, api_secret=api_secret, symbol=symbol, side=side, type=order_type, quantity=quantity, price=price)

@main.command()
@click.option('--api-key', required=True)
@click.option('--api-secret', required=True)
@click.option('--symbol', required=True, callback=validate_symbol)
@click.option('--side', required=True)
@click.option('--type', 'order_type', required=True)
@click.option('--quantity', type=float, callback=validate_positive_float, required=True)
@click.option('--price', type=float, required=False)
def place(api_key, api_secret, symbol, side, order_type, quantity, price):
    try:
        client = BinanceFuturesTestnetClient(api_key, api_secret)
        manager = OrderManager(client)
        res = manager.execute_order(symbol, side, order_type, quantity, price)
        click.secho("✔ Success!", fg="green", bold=True)
        print(f"ID: {res.get('orderId')} | Status: {res.get('status')}")
    except Exception as e:
        click.secho(f"❌ Error: {e}", fg="red")

if __name__ == '__main__': main()