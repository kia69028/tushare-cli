"""Click entry point for the tushare CLI."""

from __future__ import annotations

import inspect

import click
import pandas as pd
import tushare as ts

from . import catalog, config, help as helpmod, output, parser


@click.command(
    context_settings={"help_option_names": ["-h", "--help"]},
)
@click.argument("api_name")
@click.argument("args", nargs=-1)
@click.option(
    "--table",
    "table",
    is_flag=True,
    default=False,
    help="Output as a table instead of JSON.",
)
@click.option(
    "--head",
    type=int,
    default=None,
    help="Show only the first N rows.",
)
@click.option(
    "--api-help",
    "api_help",
    is_flag=True,
    default=False,
    help="Print the bundled help for the named API and exit (no token, no network).",
)
@click.version_option(package_name="tushare-cli", prog_name="tushare")
def main(
    api_name: str,
    args: tuple[str, ...],
    table: bool,
    head: int | None,
    api_help: bool,
) -> None:
    """Call any Tushare Pro API by name and print the result as JSON.

    \b
    Examples:
      tushare list                              # Show known A/HK/US stock APIs (JSON)
      tushare <api_name> --api-help             # Show specific api help
      tushare stock_basic list_status=L fields=ts_code,name,industry
      tushare stock_basic list_status=L fields=ts_code,name,industry --table
      tushare daily ts_code=000001.SZ start_date=20240601 end_date=20240610
      tushare daily_basic trade_date=20240610 --head 5

    Token is read from the TUSHARE_TOKEN environment variable.
    """
    # Special case: `tushare list` shows the bundled API catalog instead of
    # calling an endpoint. It does not require a token and accepts no
    # positional arguments — anything extra is almost certainly a typo.
    if api_name == "list":
        if args:
            raise click.ClickException(
                "`tushare list` takes no positional arguments "
                f"(got: {' '.join(args)})"
            )
        # `tushare list --api-help` is meaningless (list is self-describing),
        # so we just fall through to the regular catalog listing.
        click.echo(run_list(as_json=not table, head=head))
        return

    # `tushare <api> --api-help` prints the bundled help and exits without
    # touching the network or requiring a token. We still allow extra args
    # (e.g. `tushare daily ts_code=... --api-help`) because the user is
    # effectively asking "what would this call do?" — quietly drop them.
    if api_help:
        click.echo(helpmod.render_help(api_name, as_json=not table))
        return

    # 1. Resolve token (raises ClickException with a friendly hint if missing).
    token = config.get_token()

    # 2. Parse the key=value tail into kwargs (raises ValueError on bad tokens).
    try:
        kwargs = parser.parse_kwargs(args)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc

    # 3. Initialize the SDK client and dispatch to the requested API.
    pro = ts.pro_api(token)
    try:
        method = getattr(pro, api_name)
    except AttributeError as exc:
        raise click.ClickException(
            f"Unknown Tushare API: {api_name!r}. "
            "Check the name against https://tushare.pro/document/2"
        ) from exc

    try:
        df = method(**kwargs)
    except Exception as exc:  # tushare raises plain Exception on server errors
        # Fallback: some functions (e.g. pro_bar, pro_bar_vip) live at the
        # tushare module level, not on the pro client. The pro client's
        # __getattr__ proxies them, but the server endpoint doesn't exist,
        # so the call fails. If a same-named module-level function exists
        # and accepts api=<pro>, retry with api=pro so auth is reused.
        module_fn = getattr(ts, api_name, None)
        if (
            module_fn is not None
            and callable(module_fn)
            and "api" in inspect.signature(module_fn).parameters
        ):
            try:
                df = module_fn(api=pro, **kwargs)
            except Exception as exc2:
                raise click.ClickException(f"{api_name}: {exc2}") from exc2
        else:
            raise click.ClickException(f"{api_name}: {exc}") from exc

    # 4. Render and print.
    click.echo(output.render(df, as_json=not table, head=head))


def run_list(*, as_json: bool, head: int | None) -> str:
    """Render the bundled API catalog (A/HK/US stock data) as a printable string.

    Reads :mod:`tushare_cli.catalog`, flattens the nested ``{category: {name: desc}}``
    mapping into rows of ``(类别, 名称, 说明)``, and feeds them through the
    shared :func:`output.render` so the table/JSON styles match the main command.
    """
    data = catalog.load_catalog()

    rows: list[tuple[str, str, str]] = []
    # Iterate in insertion order (preserves the order in apis.json), then sort
    # by API name within each category so the table is stable and scannable.
    for category, items in data.items():
        for name in sorted(items):
            rows.append((category, name, items[name]))

    df = pd.DataFrame(rows, columns=["类别", "名称", "说明"])
    return output.render(df, as_json=as_json, head=head)


if __name__ == "__main__":
    main()
