#!/usr/bin/env python3
"""
QGIS MCP Project Manager
Interactive management tool for the multi-service QGIS MCP project
"""

import sys
import subprocess
from pathlib import Path
from typing import List, Optional


class ProjectManager:
    """Manage QGIS MCP multi-service project"""

    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.services_dir = self.base_dir / "services"
        self.services = self._discover_services()

    def _discover_services(self) -> List[str]:
        """Discover all available services"""
        if not self.services_dir.exists():
            return []
        return sorted([
            d.name for d in self.services_dir.iterdir()
            if d.is_dir() and d.name.startswith("qgis-")
        ])

    def list_services(self):
        """List all available services with status"""
        print("\n📦 Available QGIS MCP Services")
        print("=" * 60)

        for idx, service in enumerate(self.services, 1):
            service_dir = self.services_dir / service

            # Check if service has implementation
            src_dir = service_dir / "src"
            has_tools = False
            if src_dir.exists():
                tools_files = list(src_dir.rglob("*_tools.py"))
                has_tools = len(tools_files) > 0

            status = "✅ Implemented" if has_tools else "📦 Scaffold"
            print(f"{idx:2}. {service:<45} {status}")

        print("=" * 60)
        print(f"Total: {len(self.services)} services\n")

    def install_service(self, service_name: str):
        """Install a specific service"""
        if service_name not in self.services:
            print(f"❌ Error: Service '{service_name}' not found")
            return False

        service_dir = self.services_dir / service_name
        print(f"\n📥 Installing {service_name}...")

        try:
            subprocess.run(
                ["uv", "pip", "install", "-e", "."],
                cwd=service_dir,
                check=True
            )
            print(f"✅ {service_name} installed successfully\n")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Installation failed: {e}\n")
            return False

    def install_all(self):
        """Install all services"""
        print(f"\n📥 Installing all {len(self.services)} services...\n")

        success = 0
        failed = 0

        for service in self.services:
            if self.install_service(service):
                success += 1
            else:
                failed += 1

        print("\n" + "=" * 60)
        print(f"✅ Successful: {success}")
        print(f"❌ Failed: {failed}")
        print("=" * 60 + "\n")

    def validate_service(self, service_name: str):
        """Validate service structure"""
        if service_name not in self.services:
            print(f"❌ Error: Service '{service_name}' not found")
            return

        service_dir = self.services_dir / service_name
        print(f"\n🔍 Validating {service_name}...")
        print("=" * 60)

        checks = {
            "pyproject.toml": service_dir / "pyproject.toml",
            "README.md": service_dir / "README.md",
            ".env.example": service_dir / ".env.example",
            "src/ directory": service_dir / "src",
            "docs/ directory": service_dir / "docs",
        }

        all_ok = True
        for name, path in checks.items():
            exists = path.exists()
            status = "✅" if exists else "❌"
            print(f"{status} {name}")
            if not exists:
                all_ok = False

        # Check for tool implementations
        tools_dir = service_dir / "src" / service_name.replace("-", "_") / "tools"
        if tools_dir.exists():
            tool_files = list(tools_dir.glob("*_tools.py"))
            print(f"\n📝 Tool files: {len(tool_files)}")
            for tf in tool_files:
                print(f"   - {tf.name}")

        print("=" * 60)
        print(f"Status: {'✅ Valid' if all_ok else '⚠️  Incomplete'}\n")

    def run_service(self, service_name: str):
        """Run a specific service"""
        if service_name not in self.services:
            print(f"❌ Error: Service '{service_name}' not found")
            return

        print(f"\n🚀 Running {service_name}...")
        print(f"Press Ctrl+C to stop\n")

        try:
            subprocess.run([service_name], check=True)
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to run service: {e}")
        except KeyboardInterrupt:
            print(f"\n\n✅ {service_name} stopped")

    def clean_service(self, service_name: str):
        """Clean build artifacts for a service"""
        if service_name not in self.services:
            print(f"❌ Error: Service '{service_name}' not found")
            return

        service_dir = self.services_dir / service_name
        print(f"\n🧹 Cleaning {service_name}...")

        patterns = [
            "build", "dist", "*.egg-info", ".venv",
            "__pycache__", "*.pyc", "*.pyo"
        ]

        for pattern in patterns:
            for path in service_dir.rglob(pattern):
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    import shutil
                    shutil.rmtree(path)

        print(f"✅ {service_name} cleaned\n")

    def show_stats(self):
        """Show project statistics"""
        print("\n📊 Project Statistics")
        print("=" * 60)

        total_services = len(self.services)
        implemented = 0
        total_tools = 0

        for service in self.services:
            service_dir = self.services_dir / service
            src_dir = service_dir / "src"

            if src_dir.exists():
                tools_files = list(src_dir.rglob("*_tools.py"))
                if tools_files:
                    implemented += 1
                    # Count @mcp.tool() decorators
                    for tf in tools_files:
                        content = tf.read_text()
                        total_tools += content.count("@mcp.tool()")

        print(f"Total Services:      {total_services}")
        print(f"Implemented:         {implemented}")
        print(f"Pending:             {total_services - implemented}")
        print(f"Total Tools:         {total_tools}")
        print("=" * 60 + "\n")


def print_help():
    """Print help message"""
    print("""
QGIS MCP Project Manager
========================

Usage: python manage.py <command> [options]

Commands:
  list                  List all services
  install <service>     Install a specific service
  install-all           Install all services
  validate <service>    Validate service structure
  run <service>         Run a specific service
  clean <service>       Clean build artifacts
  stats                 Show project statistics
  help                  Show this help message

Examples:
  python manage.py list
  python manage.py install qgis-vector-geometry-buffer-mcp
  python manage.py validate qgis-vector-geometry-buffer-mcp
  python manage.py run qgis-vector-geometry-buffer-mcp
  python manage.py install-all
  python manage.py stats
""")


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1]
    manager = ProjectManager()

    if command == "list":
        manager.list_services()

    elif command == "install":
        if len(sys.argv) < 3:
            print("❌ Error: Service name required")
            print("Usage: python manage.py install <service-name>")
            return
        manager.install_service(sys.argv[2])

    elif command == "install-all":
        manager.install_all()

    elif command == "validate":
        if len(sys.argv) < 3:
            print("❌ Error: Service name required")
            print("Usage: python manage.py validate <service-name>")
            return
        manager.validate_service(sys.argv[2])

    elif command == "run":
        if len(sys.argv) < 3:
            print("❌ Error: Service name required")
            print("Usage: python manage.py run <service-name>")
            return
        manager.run_service(sys.argv[2])

    elif command == "clean":
        if len(sys.argv) < 3:
            print("❌ Error: Service name required")
            print("Usage: python manage.py clean <service-name>")
            return
        manager.clean_service(sys.argv[2])

    elif command == "stats":
        manager.show_stats()

    elif command == "help":
        print_help()

    else:
        print(f"❌ Unknown command: {command}")
        print_help()


if __name__ == "__main__":
    main()
