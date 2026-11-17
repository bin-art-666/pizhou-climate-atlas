import argparse
from .data.download import download
from .data.clean import clean
from .analysis.pipeline import analyze
from .visualization.charts import visualize
from .visualization.preview import create_preview
from .reporting.summary import write_report
from .reporting.catalog import write_catalog


def main():
    parser = argparse.ArgumentParser(description='Pizhou 2015-2025 ERA5 weather analysis')
    parser.add_argument('--refresh', action='store_true', help='Download a fresh response; default: use local raw cache')
    args = parser.parse_args()
    print('1/5 Loading raw weather data...', flush=True)
    payload = download(refresh=args.refresh)
    print('2/5 Validating and cleaning...', flush=True)
    frame, quality = clean(payload)
    print('3/5 Computing summaries and checking totals...', flush=True)
    tables = analyze(frame)
    print('4/5 Drawing baseline and topic figures...', flush=True)
    visualize(frame, tables)
    create_preview()
    print('5/5 Writing result report...', flush=True)
    write_report(frame, tables, quality)
    write_catalog(tables)
    print(f'Complete: {len(frame)} daily rows, {len(tables)} tables, 18 figures. See outputs/reports/analysis.md')


if __name__ == '__main__':
    main()
