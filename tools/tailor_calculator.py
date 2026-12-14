"""A calculator for the blind tailor (docs/pattern-from-description.md): a stdio MCP server with two tools and
nothing else. No files, no code, nothing about what the work is for.
  calculate: arithmetic expressions, one per line; a line may name its result (a = 3.2 * 4) for later lines.
  path_length: the length of a line through points, each segment's length, and the closed length if asked."""
import ast, json, math, sys

FUNCS = {k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "radians", "degrees", "hypot", "exp", "log", "floor", "ceil")}
FUNCS.update(abs=abs, min=min, max=max, round=round, sum=sum)
CONST = {"pi": math.pi}
OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
       ast.Pow: lambda a, b: a ** b, ast.Mod: lambda a, b: a % b, ast.FloorDiv: lambda a, b: a // b}


def ev(node, names):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](ev(node.left, names), ev(node.right, names))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = ev(node.operand, names)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.Name) and node.id in names:
        return names[node.id]
    if isinstance(node, (ast.Tuple, ast.List)):
        return [ev(e, names) for e in node.elts]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS and not node.keywords:
        return FUNCS[node.func.id](*[ev(a, names) for a in node.args])
    raise ValueError("only numbers, + - * / ** % //, brackets, names set on earlier lines, pi and: " + ", ".join(sorted(FUNCS)))


def calculate(expressions):
    names, out = dict(CONST), []
    for line in str(expressions).replace(";", "\n").split("\n"):
        line = line.strip()
        if not line:
            continue
        try:
            tree = ast.parse(line, mode="exec").body[0]
            if isinstance(tree, ast.Assign) and len(tree.targets) == 1 and isinstance(tree.targets[0], ast.Name):
                v = ev(tree.value, names)
                names[tree.targets[0].id] = v
            elif isinstance(tree, ast.Expr):
                v = ev(tree.value, names)
            else:
                raise ValueError("one expression per line, or name = expression")
            out.append(f"{line}  =>  {round(v, 6) if isinstance(v, float) else v}")
        except Exception as e:  # noqa: BLE001
            out.append(f"{line}  =>  error: {e}")
    return "\n".join(out) or "nothing to calculate"


def path_length(points, closed=False):
    P = [(float(p[0]), float(p[1])) for p in points]
    seg = [math.dist(a, b) for a, b in zip(P, P[1:])]
    text = f"segments: {[round(s, 4) for s in seg]}\nlength: {round(sum(seg), 4)}"
    if closed and len(P) > 2:
        text += f"\nclosing segment: {round(math.dist(P[-1], P[0]), 4)}\nclosed length: {round(sum(seg) + math.dist(P[-1], P[0]), 4)}"
    return text


TOOLS = [
    {"name": "calculate", "description": "Evaluate arithmetic. One expression per line; a line may be `name = expression` and later lines may use the name. Numbers, + - * / ** % //, brackets, pi, sqrt, sin, cos, tan, asin, acos, atan, atan2, radians, degrees, hypot, abs, min, max, round, sum, floor, ceil, exp, log. Angles in radians.",
     "inputSchema": {"type": "object", "properties": {"expressions": {"type": "string"}}, "required": ["expressions"]}},
    {"name": "path_length", "description": "Length of a line through 2D points in order: each segment and the total. With closed=true, also the length back to the first point.",
     "inputSchema": {"type": "object", "properties": {"points": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}}, "closed": {"type": "boolean"}}, "required": ["points"]}},
]
for raw in sys.stdin:
    try:
        m = json.loads(raw)
    except Exception:  # noqa: BLE001
        continue
    if "id" not in m:
        continue
    method, res, err = m.get("method"), None, None
    if method == "initialize":
        res = {"protocolVersion": m.get("params", {}).get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}}, "serverInfo": {"name": "calculator", "version": "1"}}
    elif method == "tools/list":
        res = {"tools": TOOLS}
    elif method == "tools/call":
        a = m["params"].get("arguments", {})
        try:
            text = calculate(a["expressions"]) if m["params"]["name"] == "calculate" else path_length(a["points"], a.get("closed", False))
            res = {"content": [{"type": "text", "text": text}]}
        except Exception as e:  # noqa: BLE001
            res = {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}
    elif method == "ping":
        res = {}
    else:
        err = {"code": -32601, "message": "unknown method"}
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": m["id"], **({"result": res} if err is None else {"error": err})}) + "\n")
    sys.stdout.flush()
