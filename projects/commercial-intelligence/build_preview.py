"""Generate a browser preview from the very same Python tables; it is not Power BI."""
import json
from pipeline import ROOT, transform, load_source
from efficiency import build_report

def build():
    tables,metrics,quality=transform(load_source())
    public=ROOT.parents[1]/'dist'
    # No contact emails are needed for the public analytics screen.
    for row in tables['Contacts']:
        row.pop('email')
    efficiency=build_report()
    (ROOT/'output/efficiency.json').write_text(json.dumps(efficiency,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    payload={'tables':tables,'metrics':metrics,'quality':quality,'efficiency':efficiency}
    (public/'intelligence-data.js').write_text('window.INTELLIGENCE_DATA = '+json.dumps(payload,ensure_ascii=False)+';\n',encoding='utf-8')

if __name__=='__main__':build()
