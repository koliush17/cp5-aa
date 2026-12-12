from alembic import context

if context.is_offline_mode():
    # `alembic upgrade head --sql` prints the SQL Server script without a server.
    context.configure(dialect_name="mssql", literal_binds=True)
else:
    # The seeder passes in its connection.
    context.configure(connection=context.config.attributes["connection"])

with context.begin_transaction():
    context.run_migrations()
