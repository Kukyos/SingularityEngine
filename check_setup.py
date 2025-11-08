"""
Setup verification script for SingularityEngine.
Run this to check if your system is ready to run the simulation.
"""

import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.10+"""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} (need 3.10+)")
        return False

def check_dependency(package_name, import_name=None):
    """Check if a Python package is installed."""
    if import_name is None:
        import_name = package_name
    
    print(f"Checking {package_name}...", end=" ")
    try:
        __import__(import_name)
        # Get version if possible
        try:
            mod = __import__(import_name)
            version = getattr(mod, '__version__', 'installed')
            print(f"✓ {version}")
        except:
            print("✓ installed")
        return True
    except ImportError:
        print("✗ not installed")
        return False

def check_ffmpeg():
    """Check if ffmpeg is available."""
    print("Checking ffmpeg...", end=" ")
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True,
                              timeout=2)
        if result.returncode == 0:
            # Extract version from first line
            first_line = result.stdout.split('\n')[0]
            print(f"✓ {first_line}")
            return True
        else:
            print("✗ not found")
            return False
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("✗ not found (optional)")
        return False

def check_gpu():
    """Try to detect GPU capability."""
    print("\nChecking GPU support...")
    
    # Try CUDA
    try:
        import taichi as ti
        ti.init(arch=ti.cuda, verbose=False)
        print("  ✓ CUDA GPU detected")
        ti.reset()
        return 'cuda'
    except:
        pass
    
    # Try Vulkan
    try:
        import taichi as ti
        ti.init(arch=ti.vulkan, verbose=False)
        print("  ✓ Vulkan GPU detected")
        ti.reset()
        return 'vulkan'
    except:
        pass
    
    # Fallback to CPU
    print("  ⚠ No GPU detected, will use CPU (slower)")
    return 'cpu'

def main():
    print("=" * 60)
    print("SingularityEngine - Setup Verification")
    print("=" * 60)
    print()
    
    all_good = True
    
    # Python version
    if not check_python_version():
        all_good = False
        print("\n⚠ Please install Python 3.10 or newer from python.org")
    
    print()
    
    # Required dependencies
    print("Required dependencies:")
    required = [
        ('taichi', 'taichi'),
        ('numpy', 'numpy'),
    ]
    
    for pkg, imp in required:
        if not check_dependency(pkg, imp):
            all_good = False
    
    print()
    
    # Optional dependencies
    print("Optional dependencies:")
    optional = [
        ('pillow', 'PIL'),
    ]
    
    for pkg, imp in optional:
        check_dependency(pkg, imp)
    
    print()
    
    # ffmpeg
    check_ffmpeg()
    
    print()
    
    # GPU check
    backend = check_gpu()
    
    print()
    print("=" * 60)
    
    if all_good:
        print("✅ Your system is ready to run SingularityEngine!")
        print()
        print("To start the simulation:")
        print("  python main.py")
        print()
        if backend == 'cpu':
            print("⚠ Note: Running on CPU will be slower.")
            print("  Consider using a CUDA or Vulkan capable GPU.")
        elif backend == 'cuda':
            print(f"🚀 CUDA GPU detected - excellent performance expected!")
        elif backend == 'vulkan':
            print(f"🚀 Vulkan GPU detected - good performance expected!")
    else:
        print("❌ Missing required dependencies.")
        print()
        print("To install missing packages:")
        print("  python -m pip install -U taichi numpy pillow")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
