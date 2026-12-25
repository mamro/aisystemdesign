import sys

if sys.prefix == sys.base_prefix:
    sys.exit("Activate .venv first")

print ("Python version:", sys.version)
print ("Python executable:", sys.executable)
print ("Python prefix:", sys.prefix)
print ("Python base prefix:", sys.base_prefix)
print ("Python path:", sys.path)
print ("Workspace Ready: Python",sys.version.split()[0]," is running in a virtual environment.")