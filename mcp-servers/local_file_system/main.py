from fastmcp import FastMCP
from pathlib import Path
from typing import Dict

mcp = FastMCP(
    name="Local File System MCP Server",
    instructions="A simple MCP server that provides access to the local file system.",    
    auth= None       
)

BASE_DIR = Path("/home/nirzar-diwan/Desktop/Personal-agent")

# ------------------------------
# Tool: List Workspace
# ------------------------------
@mcp.tool(name="list_workspace", description="List all files and folders in the workspace.")
def list_workspace_tool() -> Dict:
    """
    List all files and folders in the BASE_DIR.
    No arguments required.
    Returns structured JSON.
    """
    try:
        if not BASE_DIR.exists() or not BASE_DIR.is_dir():
            return {"status": "error", "message": f"Base directory does not exist: {BASE_DIR}"}

        files = []
        folders = []

        for item in BASE_DIR.iterdir():
            if item.is_file():
                files.append(item.name)
            elif item.is_dir():
                folders.append(item.name)

        return {
            "status": "success",
            "path": str(BASE_DIR),
            "files": files,
            "folders": folders
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}          

# ------------------------------
# Tool: Create Folder
# ------------------------------
@mcp.tool(name="create_folder", description="Create a new folder inside the workspace.")
def create_folder_tool(folder_name: str) -> Dict:
    """
    Create a folder inside BASE_DIR.
    Args:
        folder_name: Name or relative path of the folder to create
    """
    try:
        # Resolve safe path
        new_folder = (BASE_DIR / folder_name).resolve()
        if BASE_DIR not in new_folder.parents and new_folder != BASE_DIR:
            return {"status": "error", "message": "Access denied: cannot create folder outside BASE_DIR."}

        # Create the folder (including intermediate directories)
        new_folder.mkdir(parents=True, exist_ok=True)

        return {
            "status": "success",
            "message": f"Folder created at {new_folder}",
            "path": str(new_folder)
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    
# ------------------------------
# Tool: Create File
# ------------------------------
@mcp.tool(name="create_file", description="Create a new file at a specific location inside the workspace.")
def create_file_tool(file_path: str, content: str = "") -> Dict:
    """
    Create a file inside BASE_DIR at a given relative path.
    
    Args:
        file_path: Name or relative path of the file to create
        content: Optional content to write into the file
    """
    try:
        # Resolve safe path
        full_path = (BASE_DIR / file_path).resolve()
        if BASE_DIR not in full_path.parents and full_path != BASE_DIR:
            return {"status": "error", "message": "Access denied: cannot create file outside BASE_DIR."}

        # Create parent directories if they don't exist
        full_path.parent.mkdir(parents=True, exist_ok=True)

        # Write content to file
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "status": "success",
            "message": f"File created at {full_path}",
            "path": str(full_path)
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    
# ------------------------------
# Tool: Read File
# ------------------------------
@mcp.tool(name="read_file", description="Read a file from the workspace.")
def read_file_tool(file_path: str) -> Dict:
    """
    Read the contents of a file inside BASE_DIR.
    
    Args:
        file_path: Name or relative path of the file to read
    """
    try:
        # Resolve safe path
        full_path = (BASE_DIR / file_path).resolve()
        if BASE_DIR not in full_path.parents and full_path != BASE_DIR:
            return {"status": "error", "message": "Access denied: cannot read file outside BASE_DIR."}

        # Check file existence
        if not full_path.exists():
            return {"status": "error", "message": f"File does not exist: {file_path}"}
        if not full_path.is_file():
            return {"status": "error", "message": f"Not a file: {file_path}"}

        # Read file content
        content = full_path.read_text(encoding="utf-8")

        return {
            "status": "success",
            "file": str(full_path),
            "content": content
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    
@mcp.tool(name="update_file", description="Update an existing file in the workspace.")
def update_file_tool(file_path: str, content: str, mode: str = "overwrite") -> Dict:
    """
    Update a file inside BASE_DIR.
    
    Args:
        file_path: Name or relative path of the file to update
        content: The content to write or append
        mode: "overwrite" (default) to replace content, "append" to add to existing content
    """
    try:
        # Resolve safe path
        full_path = (BASE_DIR / file_path).resolve()
        if BASE_DIR not in full_path.parents and full_path != BASE_DIR:
            return {"status": "error", "message": "Access denied: cannot update file outside BASE_DIR."}

        if not full_path.exists():
            return {"status": "error", "message": f"File does not exist: {file_path}"}
        if not full_path.is_file():
            return {"status": "error", "message": f"Not a file: {file_path}"}

        # Determine write mode
        if mode == "append":
            write_mode = "a"
            # Add newline if file does not end with newline
            with open(full_path, "rb") as f:
                f.seek(0, 2)  # Move to end of file
                if f.tell() > 0:  # If file not empty
                    f.seek(-1, 2)
                    last_char = f.read(1)
                    if last_char != b'\n':
                        content = "\n" + content  # prepend newline to content
        else:
            write_mode = "w"

        # Write content
        with open(full_path, write_mode, encoding="utf-8") as f:
            f.write(content)

        return {
            "status": "success",
            "message": f"File updated at {full_path}",
            "path": str(full_path)
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}

# ------------------------------
# Run MCP Server
# ------------------------------
if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="localhost",
        port=8003
    )