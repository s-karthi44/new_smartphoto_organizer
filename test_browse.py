
import subprocess

def test_browse():
    ps_script = """
    Add-Type -AssemblyName System.Windows.Forms
    $f = New-Object System.Windows.Forms.FolderBrowserDialog
    $f.ShowNewFolderButton = $true
    if ($f.ShowDialog() -eq 'OK') {
        Write-Output $f.SelectedPath
    }
    """
    
    print("Attempting to open dialog...")
    try:
        process = subprocess.Popen(
            ["powershell", "-Command", ps_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = process.communicate()
        print(f"Return Code: {process.returncode}")
        print(f"Stdout: {stdout}")
        print(f"Stderr: {stderr}")
    except Exception as e:
        print(f"Execution failed: {e}")

if __name__ == "__main__":
    test_browse()
