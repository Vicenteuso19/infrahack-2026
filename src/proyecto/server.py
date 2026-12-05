"""Servidor MCP del proyecto. Las herramientas se definen durante el hack."""
from fastmcp import FastMCP

mcp = FastMCP("InfraHack")


@mcp.tool
def ping() -> str:
    """Herramienta de prueba para verificar que el servidor MCP funciona."""
    return "ok"


if __name__ == "__main__":
    mcp.run()
