#!/usr/bin/env python3
"""
Example demonstrating the PyEZ commit-scripts partial response issue and solution.

This example shows how to properly handle get_config() calls when using 
'commit-scripts': 'apply' to avoid losing configuration data when commit 
scripts generate warnings.
"""

from jnpr.junos import Device
from lxml import etree
from pprint import pprint

def example_with_standard_get_config(dev):
    """
    Example showing the problem with standard get_config() when commit scripts are used.
    This may only return the first child element (e.g., warnings) and lose configuration data.
    """
    print("=== Standard get_config() with commit-scripts (PROBLEMATIC) ===")
    
    try:
        data = dev.rpc.get_config(
            options={
                'database': 'committed', 
                'inherit': 'inherit', 
                'commit-scripts': 'apply'
            }
        )
        
        print("Returned element tag:", data.tag)
        print("Number of children:", len(data))
        
        print("XML structure:")
        print(etree.tostring(data, encoding='unicode', pretty_print=True)[:500] + "...")
        
    except Exception as e:
        print(f"Error: {e}")

def example_with_enhanced_get_config(dev):
    """
    Example showing the solution using get_config_with_commit_scripts().
    This returns the complete RPC response including both warnings and configuration.
    """
    print("\n=== Enhanced get_config_with_commit_scripts() (SOLUTION) ===")
    
    try:
        full_response = dev.rpc.get_config_with_commit_scripts(
            options={
                'database': 'committed', 
                'inherit': 'inherit', 
                'commit-scripts': 'apply'
            }
        )
        
        print("Full response tag:", full_response.tag)
        print("Number of children:", len(full_response))
        print("Child tags:", [child.tag for child in full_response])
        
        warnings = full_response.findall('.//warning')
        if warnings:
            print(f"\nFound {len(warnings)} warning(s):")
            for warning in warnings:
                message = warning.findtext('message')
                if message:
                    print(f"  - {message}")
        
        config = full_response.find('.//configuration')
        if config is not None:
            print(f"\nConfiguration data found with {len(config)} top-level elements")
            print("Configuration structure:")
            print(etree.tostring(config, encoding='unicode', pretty_print=True)[:500] + "...")
        else:
            print("\nNo configuration data found")
            
    except Exception as e:
        print(f"Error: {e}")

def example_with_getparent_workaround(dev):
    """
    Example showing the manual workaround using getparent() on standard get_config().
    This is what the enhanced function does internally.
    """
    print("\n=== Manual getparent() workaround ===")
    
    try:
        partial_response = dev.rpc.get_config(
            options={
                'database': 'committed', 
                'inherit': 'inherit', 
                'commit-scripts': 'apply'
            }
        )
        
        full_response = partial_response.getparent()
        
        if full_response is not None and full_response.tag == 'rpc-reply':
            print("Successfully recovered full response using getparent()")
            print("Full response tag:", full_response.tag)
            print("Number of children:", len(full_response))
            print("Child tags:", [child.tag for child in full_response])
        else:
            print("getparent() did not return expected rpc-reply element")
            
    except Exception as e:
        print(f"Error: {e}")

def main():
    """
    Main example function. 
    
    Note: This example requires actual device credentials to run.
    Uncomment and modify the connection details below.
    """
    print("PyEZ Commit Scripts Example")
    print("=" * 40)
    
    
    
    print("This example requires device credentials to run.")
    print("Uncomment and modify the connection details in main() to test.")
    print("\nFor testing without a device, run: python test_commit_scripts_issue.py")

if __name__ == "__main__":
    main()
