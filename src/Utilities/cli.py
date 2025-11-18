"""Interactive CLI for ORM (optional)"""

import sys
from typing import Optional
import argparse

from ..core.connection import BaseConnection
from ..Utilities.uri import connect_from_uri


def create_cli_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser"""
    parser = argparse.ArgumentParser(description="ORM Library CLI")
    parser.add_argument("uri", help="Database URI")
    parser.add_argument("--interactive", "-i", action="store_true", help="Start interactive mode")
    return parser


def interactive_mode(connection: BaseConnection):
    """Start interactive CLI mode"""
    print("ORM CLI - Interactive Mode")
    print("Type 'help' for commands, 'exit' to quit")
    
    while True:
        try:
            command = input("orm> ").strip()
            
            if not command:
                continue
            
            if command.lower() in ("exit", "quit", "q"):
                break
            
            if command.lower() == "help":
                print_help()
                continue
            
            # Parse and execute command
            # TODO: Implement command parsing and execution
            print(f"Command: {command}")
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")


def print_help():
    """Print help information"""
    print("""
Available commands:
  help          - Show this help
  exit/quit     - Exit the CLI
  tables        - List all tables
  schema <table> - Show table schema
  query <sql>   - Execute SQL query
  """)


def main():
    """Main CLI entry point"""
    parser = create_cli_parser()
    args = parser.parse_args()
    
    try:
        connection = connect_from_uri(args.uri)
        connection.connect()
        
        if args.interactive:
            interactive_mode(connection)
        else:
            print(f"Connected to: {args.uri}")
            # TODO: Add non-interactive commands
        
        connection.close()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

