import socket
from typing import Dict, Any

def reverse_dns_lookup(ip_str: str) -> Dict[str, Any]:
    """
    Performs a reverse DNS lookup to resolve an IP address to its hostname.
    
    This function uses Python's standard 'socket' library to query DNS servers
    for a PTR (Pointer) record associated with the given IP address.
    
    Args:
        ip_str (str): The IP address to look up.
        
    Returns:
        Dict[str, Any]: A dictionary containing the resolved hostname on success,
                        or error details if the resolution fails.
    """
    try:
        # Perform reverse DNS lookup.
        # socket.gethostbyaddr returns a tuple: (hostname, aliaslist, ipaddrlist)
        # We only need the primary hostname (index 0).
        hostname, _, _ = socket.gethostbyaddr(ip_str)
        return {
            "success": True,
            "hostname": hostname
        }
    except socket.herror:
        # herror is raised specifically when the IP address exists but does not
        # have an associated PTR record configured in DNS (Host Not Found).
        return {
            "success": False,
            "error_type": "No PTR Record",
            "message": "No reverse DNS record (PTR) found. This is common for private or unmapped public IPs."
        }
    except socket.gaierror as e:
        # gaierror (Get Address Info Error) is raised when there are issues reaching
        # the DNS server or if the address is invalid.
        return {
            "success": False,
            "error_type": "DNS Server Error",
            "message": f"DNS resolution failed. Check your network or DNS server configuration. Details: {e}"
        }
    except socket.timeout:
        # Raised if the DNS query takes too long.
        return {
            "success": False,
            "error_type": "Timeout",
            "message": "The DNS lookup request timed out. The DNS resolver may be busy or unreachable."
        }
    except Exception as e:
        # Catch-all block for any other unexpected socket errors.
        return {
            "success": False,
            "error_type": "Unexpected Error",
            "message": f"An unexpected error occurred during DNS lookup: {str(e)}"
        }
