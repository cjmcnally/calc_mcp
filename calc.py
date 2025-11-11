import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from typing import Any, Optional
from mcp.server.fastmcp import FastMCP
from sympy import sympify, Symbol, Eq, integrate, diff, solveset, S, latex, Piecewise, lambdify
from sympy.plotting import plot
import os, json, base64
import numpy as np

PLOTS_DIRECTORY = os.path.join(os.path.dirname(__file__), "plots")
os.makedirs(PLOTS_DIRECTORY, exist_ok=True)  

# Initialize MCP server
mcp = FastMCP("calculator")

def _safe_expr(expr: str):
    """
    Parse a math expression safely into a SymPy object.
    Examples:
      "sin(x) + x^2"  -> use ** for power: x**2
      "exp(-x)*cos(x)"
    """
    expr = expr.replace("^", "**")
    return sympify(expr, convert_xor=True)

def _fmt(obj) -> str:
    """Human-friendly string with LaTeX (optional) for clarity."""
    try:
        return f"{str(obj)}\nLaTeX: {latex(obj)}"
    except Exception:
        return str(obj)

@mcp.tool()
async def evaluate(expression: str) -> str:
    """
    Evaluate a numeric/symbolic expression.
    Args:
        expression: e.g., "2+3*4", "sin(pi/3)", "limit(sin(x)/x, x, 0)"
    """
    try:
        val = _safe_expr(expression)
        # Try to evaluate to a number if possible
        evaluated = val.evalf() if val.free_symbols == set() else val
        return f"Result:\n{_fmt(evaluated)}"
    except Exception as e:
        return f"Error: could not evaluate expression. Details: {e}"

@mcp.tool()
async def differentiate(expression: str, variable: str = "x", order: int = 1) -> str:
    """
    Differentiate an expression wrt a variable.
    Args:
        expression: e.g., "sin(x)*exp(x)"
        variable:   e.g., "x"
        order:      e.g., 2 for second derivative
    """
    try:
        # TODO: (optional) validate order >= 1
        # will do ....

        # TODO: create a SymPy symbol from `variable`
        x = Symbol(variable)

        # TODO: parse `expression` safely to a SymPy object using _safe_expr
        f = _safe_expr(expression)

        # TODO: compute the derivative of given order
        d = diff(f, x, order)

        # format the result using _fmt and return
        return f"diff^{order}/diff{variable}^{order} of {expression}:\n{_fmt(d)}"
    except Exception as e:
        return f"Error: differentiation failed. Details: {e}"

@mcp.tool()
async def integrate_expr(expression: str, variable: str = "x",
                         lower: Optional[str] = None,
                         upper: Optional[str] = None) -> str:
    """
    Integrate an expression (indefinite or definite).
    Args:
        expression: e.g., "exp(-x^2)"
        variable:   e.g., "x"
        lower:      e.g., "0" (omit for indefinite)
        upper:      e.g., "1" (omit for indefinite)
    """
    try:
        # TODO (optional): if exactly one of lower/upper is provided, return a helpful error.
        
        # TODO: create a SymPy symbol from `variable`
        x = Symbol(variable)

        # TODO: parse `expression` safely to a SymPy object using _safe_expr
        f = _safe_expr(expression)

        # TODO: compute the integral
        if lower is not None and upper is not None:
            lower_bound = _safe_expr(lower) # using _safe_expr
            upper_bound = _safe_expr(upper) # using _safe_expr
            definite_int = integrate(f, (x, lower_bound, upper_bound)) # using integrate(f, (x, lower_bound, upper_bound))
            return f"∫_{lower}^{upper} {expression} d{variable} =\n{_fmt(definite_int)}"
        else:
            indefinite_int = integrate(f, x) # using integrate(f, x)
            return f"∫ {expression} d{variable} =\n{_fmt(indefinite_int)} + C"
    except Exception as e:
        return f"Error: integration failed. Details: {e}"

@mcp.tool()
async def solve_equation(equation: str, variable: str = "x", domain: str = "C") -> str:
    """
    Solve equation(s) for a variable.
    Args:
        equation: e.g., "x^2 - 2 = 0" or "sin(x)=1/2"
        variable: variable to solve for
        domain:   'R' (reals) or 'C' (complex)
    """
    try:
        # TODO: create a SymPy symbol for the variable
        x = Symbol(variable)

        # TODO: handle input string
        # If equation contains "=", split into lhs and rhs
        if "=" in equation:
            lhs, rhs = equation.split("=", 1) # using .split()
            expr = Eq(lhs, rhs) # using Eq(...)
            # Otherwise, treat as "expression = 0" using Eq(...)
        else:
            expr = Eq(S.Zero) # using Eq(...) with S.Zero
            pass

#        TODO: select domain (S.Reals if domain == "R", else S.Complexes)
        dom = S.Reals if str(domain).upper().startswith("R") else S.Complexes

        # TODO: solve using solveset
        sol = solveset(expr, x, domain = dom) 

        return f"Solutions for {equation} over {domain}:\n{_fmt(sol)}"
    except Exception as e:
        return f"Error: solving failed. Details: {e}"
    
# first attempt 2D implementation
# @mcp.tool()    
# async def visualize_equation(expression: str, variable: str = "x", x_min: float = -10.0, x_max: float = 10.0) -> str:
    
#     try:
#         # TODO: create a SymPy symbol from `variable`
#         x = Symbol(variable)

#         # TODO: parse `expression` safely to a SymPy object using _safe_expr
#         f = _safe_expr(expression)

#         graph = plot(f, (x, x_min, x_max), show=False)
#         out_path = os.path.join(PLOTS_DIRECTORY, "expr.png")
#         graph.save(out_path)
#         graph.close()

#         with open(out_path, "rb") as fh:
#             b64 = base64.b64encode(fh.read()).decode("ascii")

#         # Return JSON the client can promote to an Artifact (if supported)
#         return json.dumps({
#             "artifact": {
#                 "filename": "expr.png",
#                 "mime": "image/png",
#                 "base64": b64
#             },
#             "caption": f"y = {latex(f)}; domain [{x_min}, {x_max}]"
#         })
#     except Exception as e:
#         return json.dumps({"error": str(e)})

PLOTS_DIRECTORY = os.path.join(os.path.dirname(__file__), "plots")
os.makedirs(PLOTS_DIRECTORY, exist_ok=True)

@mcp.tool()
async def visualize_equation_artifact(expression: str,
                                      variable: str = "x",
                                      x_min: float = -10.0,
                                      x_max: float = 10.0,
                                      samples: int = 800,
                                      ) -> str:
    try:
        x = Symbol(variable)
        f = sympify(expression.replace("^","**"), locals={variable: x}, convert_xor=True)
        f_np = lambdify(x, f, "numpy")

        xs = np.linspace(x_min, x_max, samples)
        ys = f_np(xs)

        fig, ax = plt.subplots(figsize=(5,3), dpi=120)
        ax.plot(xs, ys, linewidth=2, label=f"$y = {latex(f)}$")
        ax.set_title(f"{variable}-domain: [{x_min}, {x_max}]")
        ax.set_xlabel(variable); ax.set_ylabel("y")
        ax.axhline(0, color="black", lw=0.8, alpha=0.6)
        ax.axvline(0, color="black", lw=0.8, alpha=0.6)
        ax.grid(True, alpha=0.3)
        ax.legend()
        fig.tight_layout()

        out_path = os.path.join(PLOTS_DIRECTORY, "expr.png")
        fig.savefig(out_path, bbox_inches="tight")
        plt.close(fig)

        with open(out_path, "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode("ascii")

        # Lightweight metrics (min/max on sampled grid)
        xs = np.linspace(x_min, x_max, samples)
        yf = np.vectorize(lambda t: float(f.subs({x: t})))
        ys = yf(xs)
        i_min, i_max = int(np.argmin(ys)), int(np.argmax(ys))
        metrics = {
            "xmin": float(xs[i_min]), "ymin": float(ys[i_min]),
            "xmax": float(xs[i_max]), "ymax": float(ys[i_max]),
        }

        return json.dumps({
            "artifact": {"filename": "expr.png", "mime": "image/png", "base64": b64},
            "caption": f"y = {latex(f)}; domain [{float(x_min)}, {float(x_max)}]",
            "metrics": metrics
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

# sources: https://matplotlib.org/3.5.0/tutorials/toolkits/mplot3d.html
@mcp.tool()
async def three_d_visualization(expression: str,
                                      variable: str = "x",
                                      variable2: str = "y",
                                      x_min: float = -10.0,
                                      x_max: float = 10.0,
                                      y_min: float = -10.0,
                                      y_max: float = 10.0,
                                      samples: int = 800,
                                      ) -> str:
    try:
        # intitialize variables
        x = Symbol(variable)
        y = Symbol(variable2)

        # parse safely
        f = sympify(expression.replace("^","**"), locals={variable: x, variable2: y}, convert_xor=True)
        f_np = lambdify((x, y), f, "numpy")

        # build grid
        xs = np.linspace(x_min, x_max, samples)
        ys = np.linspace(y_min, y_max, samples)
        X, Y = np.meshgrid(xs, ys, indexing="xy")
        
        # evaluate
        Z = f_np(X, Y)
        Z = np.array(Z, dtype=np.float64)
        Z = np.where(np.isfinite(Z), Z, np.nan)

        # plot on 3d surface
        fig = plt.figure(figsize=(6,4), dpi=120)
        ax = fig.add_subplot(111, projection="3d")
        ax.plot_surface(X, Y, Z, rstride=4, cstride=4, cmap="viridis", edgecolor="none")
        ax.set_title(f"z = {latex(f)}")
        ax.set_xlabel(variable)
        ax.set_ylabel(variable2)
        ax.set_zlabel("z")
        fig.tight_layout()

        # rendered path
        out_path = os.path.join(PLOTS_DIRECTORY, "expr3d.png")
        fig.savefig(out_path, bbox_inches="tight")
        plt.close(fig)

        # Lightweight metrics (min/max on sampled grid)
        idx_min = np.unravel_index(np.nanargmin(Z), Z.shape)
        idx_max = np.unravel_index(np.nanargmax(Z), Z.shape)
        metrics = {
            "z_min": float(Z[idx_min]),
            "at": {variable: float(X[idx_min]), variable2: float(Y[idx_min])},
            "z_max": float(Z[idx_max]),
            "at_max": {variable: float(X[idx_max]), variable2: float(Y[idx_max])},
        }

        with open(out_path, "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode("ascii")

        # return a json dump, make claude understand that this is an artifact and not to make it's own.
        return json.dumps({
            "artifact": {"filename": "expr3d.png", "mime": "image/png", "base64": b64},
            "caption": f"z = {latex(f)}; {variable}∈[{x_min}, {x_max}], {variable2}∈[{y_min}, {y_max}]",
            "metrics": metrics
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

# @mcp.tool()
# async def visualization_browser(expression: str) -> str:
#     return 

def main():
    # Use stdio transport for Claude Desktop integration
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
