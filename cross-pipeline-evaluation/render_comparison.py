"""Render schema matching and resource usage across pipeline runs."""

from render_reports import TABLE_REPORTS, plot_matching_reports, write_table


def render_comparison(results_dir, runs, *, similarity_enabled=None):
    labels = (("pipeline", "Pipeline"), ("model", "Model"), ("alias", "Graph alias"))
    for filename, title, key, columns in TABLE_REPORTS:
        columns = tuple(
            (field, "Local processing (s)" if field == "python" else label)
            for field, label in columns
        )
        write_table(results_dir / filename, title, key, columns, runs, labels=labels, show_count=True)
    plot_matching_reports(
        results_dir, runs, legend_key="alias", category="run", similarity_enabled=similarity_enabled,
    )
