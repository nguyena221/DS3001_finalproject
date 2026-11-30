"""Execute the notebook in a fresh local kernel; save outputs only in ignored cache."""
import json,subprocess,sys,base64,hashlib
from importlib.metadata import version
from imdb_merge_helpers import ROOT

def main():
    import nbformat
    from nbclient import NotebookClient
    # Register inside this environment, not a shared/global Python installation.
    subprocess.run([sys.executable,"-m","ipykernel","install","--prefix",sys.prefix,"--name","ds3001","--display-name","DS3001"],check=True)
    notebook=nbformat.read(ROOT/"notebook.ipynb",as_version=4)
    destination=ROOT/"data/cache/notebook_verified.ipynb"
    destination.parent.mkdir(parents=True,exist_ok=True)
    def progress(cell,cell_index,**kwargs):
        first="".join(cell.source).splitlines()[0] if cell.source else ""
        print(f"Executing cell {cell_index+1}/{len(notebook.cells)}: {first[:90]}",flush=True)
    client=NotebookClient(notebook,timeout=1800,kernel_name="ds3001",resources={"metadata":{"path":str(ROOT)}},on_cell_start=progress)
    try:client.execute()
    finally:nbformat.write(notebook,destination)
    # Source can have wording edits during a run, but executed code must match.
    source=nbformat.read(ROOT/"notebook.ipynb",as_version=4)
    assert [c.source for c in notebook.cells if c.cell_type=="code"] == [c.source for c in source.cells if c.cell_type=="code"], "Source code changed during verification"
    for executed,current in zip(notebook.cells,source.cells):
        if current.cell_type=="markdown":executed.source=current.source
    nbformat.write(notebook,destination)
    figures=ROOT/"data/processed/figures";figures.mkdir(parents=True,exist_ok=True)
    image_count=0
    for cell_index,cell in enumerate(notebook.cells):
        for output_index,output in enumerate(cell.get("outputs",[])):
            payload=output.get("data",{}).get("image/png")
            if payload:
                (figures/f"cell_{cell_index+1:02d}_{output_index}.png").write_bytes(base64.b64decode(payload))
                image_count+=1
    record={"success":True,"source_sha256":hashlib.sha256((ROOT/"notebook.ipynb").read_bytes()).hexdigest(),"executed_code_cells":sum(c.cell_type=="code" for c in notebook.cells),"plot_images":image_count,"test_evaluated":bool(json.loads((ROOT/"data/processed/final_test_results.json").read_text()).get("test_evaluated")) if (ROOT/"data/processed/final_test_results.json").exists() else False,"package_versions":{name:version(name) for name in ["pandas","numpy","scikit-learn","matplotlib","seaborn","nbclient"]}}
    (ROOT/"data/processed/notebook_verification.json").write_text(json.dumps(record,indent=2),encoding="utf-8")
    print(f"Verified notebook saved locally: {destination}",flush=True)
    print("Source notebook remains output-free for public GitHub.",flush=True)

if __name__=="__main__":main()
