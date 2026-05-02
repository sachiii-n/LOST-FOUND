from PyQt5.QtWidgets import QApplication
from lost_item_dialog import LostItemDialog
from found_item_dialog import FoundItemDialog
import sys
app = QApplication(sys.argv)

# ---- TEST ONLY ONE AT A TIME ----

# To test Lost:
#print("=== TESTING LOST ITEM DIALOG ===")
#lost_dlg = LostItemDialog()
#if lost_dlg.exec_() == LostItemDialog.Accepted:
#   print("✅ Lost item submitted!")
#   for key, value in lost_dlg.result_data.items():
#     print(f"   {key}: {value}")
#else:
#   print("❌ Cancelled.")
#sys.exit()

# ---- Comment above and uncomment below to test Found ----

print("=== TESTING FOUND ITEM DIALOG ===")
found_dlg = FoundItemDialog()
if found_dlg.exec_() == FoundItemDialog.Accepted:
   print("✅ Found item submitted!")
   for key, value in found_dlg.result_data.items():
        print(f"   {key}: {value}")
else:
    print("❌ Cancelled.")
sys.exit()  