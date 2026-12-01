"""Project-only runtime data directory switch for the normal standalone EXE."""
from nuitka.plugins.PluginBase import NuitkaPluginBase
class CashStudioLayoutPlugin(NuitkaPluginBase):
 plugin_name='cash-studio-layout'
 plugin_desc='Use CashStudioData/App for standalone modules and resources.'
 def getPreprocessorSymbols(self,onefile):
  return {'CASH_STUDIO_DATA_LAYOUT':'1'}if not onefile else{}
