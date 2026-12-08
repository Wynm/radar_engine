import sys
import os
import json
import math
import argparse

class MCPBinaryInspector:
    """
    Micro-SaaS Core: Automated Binary File & Byte Structure Analyzer for AI Agents.
    Extracts structural metadata, formats, Shannon entropy, and ASCII strings
    to construct context prompts for LLM/MCP reverse engineering agents.
    """
    def __init__(self, data: bytes):
        self.data = data
        self.size = len(data)

    def detect_format(self) -> str:
        if self.data.startswith(b'MZ'):
            return "PE Executable (Windows Executable/DLL)"
        elif self.data.startswith(b'\x7fELF'):
            return "ELF Executable (Linux/Unix Binary)"
        elif self.data.startswith(b'\xca\xfe\xba\xbe') or self.data.startswith(b'\xcf\xfa\xed\xfe'):
            return "Mach-O Executable (macOS/iOS Binary)"
        elif self.data.startswith(b'PK\x03\x04'):
            return "ZIP Archive / Compressed Binary Package"
        elif self.data.startswith(b'\x1f\x8b'):
            return "GZIP Compressed Stream"
        return "Raw Binary / Unknown File Format"

    def calculate_entropy(self) -> float:
        """Calculates Shannon Entropy (0.0 to 8.0) to detect packing/encryption."""
        if not self.data:
            return 0.0
        byte_counts = [0] * 256
        for b in self.data:
            byte_counts[b] += 1
        entropy = 0.0
        for count in byte_counts:
            if count > 0:
                p = count / self.size
                entropy -= p * math.log2(p)
        return round(entropy, 4)

    def extract_strings(self, min_length: int = 4, max_results: int = 25) -> list:
        """Extracts printable ASCII strings for threat intelligence / signature analysis."""
        strings = []
        current = []
        for byte in self.data:
            if 32 <= byte <= 126:  # Printable ASCII range
                current.append(chr(byte))
            else:
                if len(current) >= min_length:
                    strings.append("".join(current))
                current = []
        if len(current) >= min_length:
            strings.append("".join(current))
        return strings[:max_results]

    def analyze(self) -> dict:
        fmt = self.detect_format()
        entropy = self.calculate_entropy()
        strings = self.extract_strings()
        is_packed = entropy > 7.25

        return {
            "status": "success",
            "binary_size_bytes": self.size,
            "detected_format": fmt,
            "shannon_entropy": entropy,
            "is_packed_or_encrypted": is_packed,
            "extracted_strings_sample": strings,
            "ai_agent_context": (
                f"Binary Format: '{fmt}'. Size: {self.size} bytes. "
                f"Entropy Score: {entropy}/8.0 ({'High/Packed' if is_packed else 'Normal'}). "
                f"Found {len(strings)} key operational strings for reverse-engineering."
            )
        }

def run_self_test():
    print("[*] Starting MCP Binary Inspector Self-Test...")
    
    # Generate mock executable binary payload (ELF Header + ASCII Payload + Dummy instructions)
    mock_elf_header = b"\x7fELF\x02\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00"
    mock_payload = b"main_routine_entry\x00security_token_check\x00mcp_agent_hook\x00"
    mock_padding = b"\x90\x31\xc0\xc3" * 16  # NOP & XOR instructions pattern
    mock_binary = mock_elf_header + mock_padding + mock_payload

    inspector = MCPBinaryInspector(mock_binary)
    result = inspector.analyze()

    # Assertions for validation
    assert result["status"] == "success", "Analysis failed!"
    assert result["detected_format"] == "ELF Executable (Linux/Unix Binary)", "Format detection error!"
    assert "main_routine_entry" in result["extracted_strings_sample"], "String extraction error!"
    assert result["shannon_entropy"] > 0, "Entropy calculation error!"

    print("[+] Self-Test Completed Successfully!")
    print("[+] Output JSON Structure:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("\n[RESULT] SELF-TEST PASSED: READY FOR PRODUCTION / MCP INTEGRATION.")

def main():
    parser = argparse.ArgumentParser(description="MCP AI Binary Inspector Micro-Service Core")
    parser.add_argument("--self-test", action="store_true", help="Execute self-test suite")
    parser.add_argument("--file", type=str, help="Target binary file path for analysis")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)

    if args.file:
        if not os.path.isfile(args.file):
            print(json.dumps({"status": "error", "message": f"File not found: {args.file}"}))
            sys.exit(1)
        with open(args.file, "rb") as f:
            data = f.read()
        inspector = MCPBinaryInspector(data)
        print(json.dumps(inspector.analyze(), indent=2, ensure_ascii=False))
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
