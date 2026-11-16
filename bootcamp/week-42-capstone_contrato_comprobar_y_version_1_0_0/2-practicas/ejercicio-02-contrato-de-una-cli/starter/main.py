"""Ejercicio 02 · El contrato de una CLI: su superficie, qué la rompe y cómo no romperla.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

from typing import Annotated

import typer
from typer.testing import CliRunner

runner = CliRunner()


def make_v1() -> typer.Typer:
    """La versión 1.4.0 de una CLI pequeña: dos comandos."""
    app = typer.Typer(add_completion=False)

    @app.command()
    def resumir(
        archivo: Annotated[str, typer.Argument(metavar="ARCHIVO")],
        desde: Annotated[str | None, typer.Option("--desde")] = None,
    ) -> None:
        print(f"resumen de {archivo}")

    @app.command()
    def exportar(
        archivo: Annotated[str, typer.Argument(metavar="ARCHIVO")],
        salida: Annotated[str, typer.Option("--salida", "-o")] = "salida.csv",
    ) -> None:
        print(f"{archivo} exportado a {salida}")

    return app


print("Ejercicio 02 · El contrato de una CLI")
print(runner.invoke(make_v1(), ["exportar", "datos.csv", "--salida", "x.csv"]).stdout, end="")

# ============================================
# PASO 1: La superficie de una CLI
# ============================================
# Descomenta las siguientes líneas:


# def surface(app: typer.Typer) -> dict[str, dict[str, bool]]:
#     """Cada comando, con cada forma de sus opciones y sus argumentos: ¿obligatorio?"""
#     result = {}
#     for name, command in typer.main.get_group(app).commands.items():
#         params = {}
#         for param in command.params:
#             if param.param_type_name == "option":
#                 for option in (*param.opts, *param.secondary_opts):
#                     params[option] = param.required
#             else:
#                 params[param.human_readable_name] = param.required
#         result[name] = params
#     return result


# print("\n--- PASO 1 ---")
# V1 = surface(make_v1())
# for name, params in sorted(V1.items()):
#     print(f"{name}: {params}")

# ============================================
# PASO 2: Comparar dos superficies
# ============================================
# Descomenta las siguientes líneas:


# def make_v2() -> typer.Typer:
#     """Una versión nueva: renombra --salida, añade --hasta y un comando."""
#     app = typer.Typer(add_completion=False)

#     @app.command()
#     def resumir(
#         archivo: Annotated[str, typer.Argument(metavar="ARCHIVO")],
#         desde: Annotated[str | None, typer.Option("--desde")] = None,
#         hasta: Annotated[str | None, typer.Option("--hasta")] = None,
#     ) -> None:
#         print(f"resumen de {archivo}")

#     @app.command()
#     def exportar(
#         archivo: Annotated[str, typer.Argument(metavar="ARCHIVO")],
#         destino: Annotated[str, typer.Option("--destino", "-o")] = "salida.csv",
#     ) -> None:
#         print(f"{archivo} exportado a {destino}")

#     @app.command()
#     def comprobar() -> None:
#         print("listo")

#     return app


# def compare(old: dict, new: dict) -> list[tuple[str, str, bool]]:
#     changes = [(name, "quitado", True) for name in old.keys() - new.keys()]
#     changes += [(name, "nuevo", False) for name in new.keys() - old.keys()]
#     for name in old.keys() & new.keys():
#         before, after = old[name], new[name]
#         changes += [(f"{name} {p}", "quitado", True) for p in before.keys() - after.keys()]
#         changes += [(f"{name} {p}", "nuevo", after[p]) for p in after.keys() - before.keys()]
#     return sorted(changes)


# print("\n--- PASO 2 ---")
# for what, how, breaking in compare(V1, surface(make_v2())):
#     print(f"{what:<18} {how:<8} {'rompe' if breaking else 'no rompe'}")

# ============================================
# PASO 3: El script que se rompe
# ============================================
# Descomenta las siguientes líneas:

# SCRIPT = ["exportar", "datos.csv", "--salida", "x.csv"]

# print("\n--- PASO 3 ---")
# for version, app in [("1.4.0", make_v1()), ("v2", make_v2())]:
#     result = runner.invoke(app, SCRIPT)
#     lines = [line.strip("│ ") for line in (result.stdout + result.stderr).splitlines()]
#     said = next(line for line in lines if "exportado" in line or "No such option" in line)
#     print(f"{version}: código {result.exit_code} · {said}")

# ============================================
# PASO 4: Qué versión pide
# ============================================
# Descomenta las siguientes líneas:


# def needed(version: tuple[int, int, int], changes: list[tuple[str, str, bool]]) -> str:
#     major, minor, patch = version
#     if any(breaking for _, _, breaking in changes):
#         return f"{major + 1}.0.0"
#     if changes:
#         return f"{major}.{minor + 1}.0"
#     return f"{major}.{minor}.{patch}"


# print("\n--- PASO 4 ---")
# print(f"de 1.4.0 con la v2: {needed((1, 4, 0), compare(V1, surface(make_v2())))}")

# ============================================
# PASO 5: Deprecar en vez de romper
# ============================================
# Descomenta las siguientes líneas:


# def make_v3() -> typer.Typer:
#     """Como la v2, pero --salida sigue funcionando, oculta, y avisa de que se irá."""
#     app = typer.Typer(add_completion=False)
#     app.registered_commands = [
#         command
#         for command in make_v2().registered_commands
#         if command.callback is not None and command.callback.__name__ != "exportar"
#     ]

#     @app.command()
#     def exportar(
#         archivo: Annotated[str, typer.Argument(metavar="ARCHIVO")],
#         destino: Annotated[str, typer.Option("--destino", "-o")] = "salida.csv",
#         salida: Annotated[str | None, typer.Option("--salida", hidden=True)] = None,
#     ) -> None:
#         if salida is not None:
#             print("aviso: --salida se quitará en la 2.0.0; usa --destino")
#             destino = salida
#         print(f"{archivo} exportado a {destino}")

#     return app


# print("\n--- PASO 5 ---")
# v3 = make_v3()
# for what, how, breaking in compare(V1, surface(v3)):
#     print(f"{what:<18} {how:<8} {'rompe' if breaking else 'no rompe'}")
# print(f"de 1.4.0 con la v3: {needed((1, 4, 0), compare(V1, surface(v3)))}")
# print(runner.invoke(v3, SCRIPT).stdout, end="")
