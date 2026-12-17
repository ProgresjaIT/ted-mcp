FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY ted_mcp ./ted_mcp
RUN pip install --no-cache-dir 'mcp>=2,<3' && pip install --no-cache-dir --no-deps .
ENV MCP_TRANSPORT=streamable-http MCP_HOST=0.0.0.0 MCP_PORT=8000
EXPOSE 8000
CMD ["ted-mcp"]
