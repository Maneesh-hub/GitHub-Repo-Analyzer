import ast

def analyze_python_file(source_code:str,file_path:str):

    try:
        tree=ast.parse(source_code)

    except SyntaxError as error:

        return {
            "file": file_path,
            "language": "Python",
            "status": "syntax_error",
            "error": str(error),
            "functions": [],
            "classes": [],
            "imports": []
        }

    functions=[]
    classes=[]
    imports=[]

    for node in ast.walk(tree):

        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            functions.append({
                "name":node.name,
                "line":node.lineno,
                "arguments":[
                    argument.arg
                    for argument in node.args.args
                ]
            })

        elif isinstance(node,ast.ClassDef):

            classes.append({
                "name":node.name,
                "line":node.lineno,
                "methods":[
                    item.name
                    for item in node.body
                    if isinstance(
                        item,(ast.FunctionDef,ast.AsyncFunctionDef)
                    )
                ]
            })

        elif isinstance(node,ast.Import):

            for alias in node.names:
                imports.append(alias.name)

        elif isinstance(node,ast.ImportFrom):
            imports.append({
                "module":node.module,
                "names":[
                    alias.name
                     for alias in node.names
                ]
            })

    return{
        "file": file_path,
        "language": "Python",
        "status": "success",
        "total_lines": len(source_code.splitlines()),
        "total_functions": len(functions),
        "total_classes": len(classes),
        "total_imports": len(imports),
        "functions": functions,
        "classes": classes,
        "imports": imports   
    }