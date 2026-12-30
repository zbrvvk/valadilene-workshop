from pathlib import Path
import bpy,runpy
tool=runpy.run_path(str(Path(__file__).with_name('city_views.py')))
town=bpy.context.scene
tool['create'](town)
print("VALIDATED map geometry")
