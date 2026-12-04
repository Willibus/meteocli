"""Interface en ligne de commande."""

import logging

import click
from rich.console import Console
from rich.table import Table

from meteocli.api import WeatherError, fetch_forecast, geocode
from meteocli.models import parse_forecast
from meteocli.weather_codes import describe_code

logger = logging.getLogger(__name__)


def setup_logging(verbose: int) -> None:
    """Configure le niveau de log : 0 = CRITICAL, 1 = INFO, 2 et plus = DEBUG."""
    levels = {0: logging.CRITICAL, 1: logging.INFO}
    logging.basicConfig(
        level=levels.get(verbose, logging.DEBUG),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )


@click.command()
@click.argument("city")
@click.option(
    "--days",
    default=3,
    type=click.IntRange(1, 7),
    show_default=True,
    help="Nombre de jours de prévision (1 à 7).",
)
@click.option("-v", "--verbose", count=True, help="-v : infos, -vv : débogage.")
@click.version_option(package_name="meteocli")
def main(city: str, days: int, verbose: int) -> None:
    """Affiche la météo actuelle et les prévisions pour CITY."""
    setup_logging(verbose)
    console = Console()
    try:
        place = geocode(city)
        raw = fetch_forecast(place.latitude, place.longitude, days)
        current, forecast = parse_forecast(raw)
    except WeatherError as exc:
        raise click.ClickException(str(exc)) from exc
    except (KeyError, TypeError) as exc:
        logger.critical("Réponse de l'API inexploitable, champ en cause : %s", exc)
        raise click.ClickException("Réponse inattendue de l'API") from exc

    console.print(f"[bold]{place.name}[/bold] ({place.country})")
    console.print(
        f"Maintenant : {current.temperature} °C, vent {current.wind_speed} km/h, "
        f"{describe_code(current.code)}"
    )

    table = Table(title=f"Prévisions sur {days} jour(s)")
    for col in ("Date", "Min °C", "Max °C", "Pluie mm", "Temps"):
        table.add_column(col)
    for day in forecast:
        table.add_row(
            day.date,
            str(day.t_min),
            str(day.t_max),
            str(day.precipitation),
            describe_code(day.code),
        )
    console.print(table)


if __name__ == "__main__":
    main()
