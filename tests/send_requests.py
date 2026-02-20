import requests

URL = "http://127.0.0.1:8000/analyze"
def make_file_tuple(path):
    return ('multi_gene.vcf', open(path, 'rb'))

drugs = ['CLOPIDOGREL','WARFARIN','SIMVASTATIN']

for d in drugs:
    data = {'drug': d}
    try:
        files = {'file': make_file_tuple('tests/multi_gene.vcf')}
        r = requests.post(URL, files=files, data=data, timeout=10)
        print('===', d, 'status', r.status_code)
        print(r.text)
    except Exception as e:
        print('Error', e)
