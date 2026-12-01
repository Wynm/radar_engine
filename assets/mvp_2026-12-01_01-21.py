import sys
import json
import argparse
from datetime import datetime

class UELuaModGenerator:
    """
    نواة خدمة أتمتة توليد سكريبتات Lua المخصصة لمحرك Unreal Engine (UE4/UE5).
    تعتمد على تحليل فئات الألعاب (SDK Classes) وإنشاء روابط الربط (Hooks) تلقائياً.
    """
    def __init__(self, game_name="GenericUEGame"):
        self.game_name = game_name

    def generate_lua_mod(self, target_class, properties, functions):
        """توليد كود Lua متوافق مع محمل التعديلات للتحكم في كائنات اللعبة"""
        lua_code = f"-- ==============================================\n"
        lua_code += f"-- Auto-Generated UE Mod Script for: {self.game_name}\n"
        lua_code += f"-- Target Class: {target_class}\n"
        lua_code += f"-- Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        lua_code += f"-- ==============================================\n\n"
        
        lua_code += f"local TargetClass = StaticFindObject('{target_class}')\n"
        lua_code += "if not TargetClass then\n"
        lua_code += f"    print('[UE_MOD_ERR] Target class not found: {target_class}')\n"
        lua_code += "    return\n"
        lua_code += "end\n\n"

        lua_code += "-- [1] Property Accessors\n"
        for prop, p_type in properties.items():
            lua_code += f"function Get_{prop}(instance)\n"
            lua_code += f"    -- Type: {p_type}\n"
            lua_code += f"    return instance['{prop}']\n"
            lua_code += f"end\n\n"

        lua_code += "-- [2] Function Hooks & Execution\n"
        for fn in functions:
            lua_code += f"RegisterHook('{target_class}:{fn}', function(self, params)\n"
            lua_code += f"    print('[UE_MOD_HOOK] Intercepted: {fn} on ' .. tostring(self))\n"
            lua_code += f"end)\n\n"

        return lua_code

    def parse_sdk_schema(self, raw_json):
        """تحليل ومعالجة هيكل البيانات المستخرج من SDK اللعبة"""
        try:
            data = json.loads(raw_json)
            classes_count = len(data.get("classes", []))
            return {"status": "success", "classes_parsed": classes_count, "data": data}
        except json.JSONDecodeError as e:
            return {"status": "error", "message": str(e)}

def run_self_test():
    """اختبار ذاتي مستقل لا يغير أي ملفات نظام ويوضح آلية العمل"""
    print("=== STARTING SELF-TEST: UE LUA MOD AUTOMATION ENGINE ===")
    
    # 1. اختبار محاكاة SDK Schema
    mock_sdk_data = json.dumps({
        "game_name": "UnrealShooter_UE5",
        "classes": [
            {
                "name": "SDK_BP_HeroPlayer_C",
                "properties": {"Health": "float", "Stamina": "float", "bIsInvulnerable": "bool"},
                "functions": ["ServerReceiveDamage", "ClientOnDeath"]
            }
        ]
    })

    generator = UELuaModGenerator(game_name="UnrealShooter_UE5")
    
    # 2. اختبار التحليل
    parsing_result = generator.parse_sdk_schema(mock_sdk_data)
    assert parsing_result["status"] == "success", "Failed to parse SDK schema"
    assert parsing_result["classes_parsed"] == 1, "Class count mismatch"
    print("[PASS] SDK Schema Parsing Test Passed.")

    # 3. اختبار توليد كود Lua
    cls = parsing_result["data"]["classes"][0]
    generated_code = generator.generate_lua_mod(
        cls["name"], 
        cls["properties"], 
        cls["functions"]
    )
    
    assert "StaticFindObject('SDK_BP_HeroPlayer_C')" in generated_code, "Class lookup missing in generated code"
    assert "RegisterHook('SDK_BP_HeroPlayer_C:ServerReceiveDamage'" in generated_code, "Hook missing in generated code"
    print("[PASS] Lua Code Generation Test Passed.")
    
    print("\n--- SAMPLE GENERATED LUA MOD SCRIPT OUTPUT ---")
    print(generated_code)
    print("==================================================")
    print("=== SELF-TEST RESULT: ALL TESTS PASSED (100%) ===")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="Unreal Engine Lua Mod Automation Core")
    parser.add_argument("--self-test", action="store_true", help="Run non-destructive internal test suite")
    parser.add_argument("--game", type=str, default="UE4_Game", help="Game Name")
    parser.add_argument("--target-class", type=str, help="Target UE Class Name")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    if not args.target_class:
        print("Unreal Engine Lua Modding Core CLI")
        print("Usage: python script.py --game <GameName> --target-class <ClassName>")
        print("Or run verification test using: python script.py --self-test")
        sys.exit(0)

    gen = UELuaModGenerator(game_name=args.game)
    code = gen.generate_lua_mod(args.target_class, {"Health": "float"}, ["OnDamage"])
    print(code)

if __name__ == "__main__":
    main()
