'''
HTML load and save
'''

# import modules
# HTML
import requests

# pandas to html
# from pandas import to_html


class Response(object):
    ''' html data '''

    header = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36'}
    params = {}

    def __init__(self, url) -> None:
        ''' constructor '''
        self.url      = url
        self.response = requests.get(self.url, headers=self.header, params=self.params)

    def fix_encoding(self):
        '''' correct wrong encoding of html data '''

        try:
            self.response.encoding = self.response.apparent_encoding
        except Exception as e:
            print(e)

    def output_response(self):
        ''' output response '''

        self.fix_encoding()

        try:
            return self.response.text
        except Exception as e:
            print(f'Response status code: {self.response.status_code}\n')
            print(e)


class Output(object):
    ''' output object for browser '''

    def __init__(self, filename, input_data):
        ''' constructor '''

        self.filename = filename
        self.data     = input_data

    def write_output(self):
        ''' write out html output '''

        self.html_out = self.data.to_html(justify='center', escape=False, table_id='sortable')

        with open(self.filename, 'w') as f:
            f.write(
                '''<!DOCTYPE html>
    <html lang="en"/>

    <head>

    <link href="style.css" rel="stylesheet">

    </head>

    <script src="sorttable.js"></script>
    <script src="function.js"></script>

    <body>

    <section class="container">

        <h1>Table Filter</h1>

        <input type="search" class="light-table-filter" data-table="table-info" placeholder="Filter/Search">
            '''
            )
            f.write(self.html_out.replace('class="dataframe"', 'class="table-info table"'))
            f.write(
                '''
    </section>

    </body>

    </html>
            '''
            )
