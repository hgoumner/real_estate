#!/home/hristo/miniconda3/envs/jobsearch/bin/python
''' Scraper module for imot.bg '''

# import modules
# HTML
import requests

# JSON
import json

# scraping
from bs4 import BeautifulSoup
import re

# data collection
import pandas as pd
from numpy import NaN

class Response(object):
    ''' html data '''

    header = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36'}
    params = {}

    def __init__(self, url) -> None:
        ''' constructor '''
        self.url = url
        self.get_response()

    def get_response(self):
        ''' obtain html response '''

        self.response = requests.get(self.url, headers=self.header, params=self.params)
        self.fix_encoding()

    def fix_encoding(self):
        '''' correct wrong encoding of html data '''

        try:
            self.response.encoding = self.response.apparent_encoding
        except Exception as e:
            print(e)

    def output_response(self):
        ''' output response '''

        try:
            return self.response.text
        except Exception as e:
            print(f'Response status code: {self.response.status_code}\n')
            print(e)


class Offer(object):
    ''' offer data '''

    def __init__(self, soup, selectors) -> None:
        self.offer     = soup
        self.selectors = selectors
        self.get_offer_data()

    def get_offer_data(self):
        ''' extract offer data from HTML '''

        try:
            raw_price = self.offer.find(
                name=self.selectors['price']['type'],
                attrs={self.selectors['price']['key']: self.selectors['price']['value']}
            ).get_text()
            price    = ''.join(raw_price.split()[:-1])
            currency = raw_price.split()[-1:][0]
            if 'EUR' not in currency:
                price    = round(int(price)*1.95583)
                currency = 'EUR'
        except:
            price    = NaN
            currency = NaN
        try:
            location = self.offer.find(
                name=self.selectors['location']['type'],
                attrs={self.selectors['location']['key']: self.selectors['location']['value']}
            ).get_text()
            city_town = location.split(', ')[0]
            province  = location.split(', ')[1].split()[1]
        except:
            city_town = NaN
            province  = NaN
        try:
            map = 'https://www.google.com/maps?q=' + ' '.join([city_town, province, 'България']).replace(' ', '%20')
        except:
            map = NaN
        try:
            image = 'https:' + self.offer.find(
                name=self.selectors['image']['type'],
                attrs={self.selectors['image']['key']: re.compile(self.selectors['image']['value'])}
            ).get('src')
        except:
            image = NaN

        self.output = [image, price, currency, city_town, province, map]

    def output_data(self):
        return self.output

    def __repr__(self):
        return self.offer


class RealEstate(object):
    ''' class containing all offer data '''

    def __init__(self, site_name='imotbg') -> None:
        ''' constructor '''

        self.site_name  = site_name
        self.offer_data = pd.DataFrame(columns=['image', 'price', 'currency', 'city/town', 'province', 'map'])

    def load_json(self):
        ''' load site tags '''

        try:
            with open('./site_data.json', 'r') as f:
                site_info = json.load(f)

            self.url       = site_info[self.site_name]['start_url']
            self.selectors = site_info[self.site_name]['selectors']

        except Exception as e:
            print(e)

    def get_html(self):
        ''' get html from response '''
        self.response_text = Response(self.url).output_response()

    def save_html(self):
        ''' get html from response '''
        with open('./testing.html', 'w') as f:
            f.write(Response(self.url).output_response())

    def get_test(self):
        ''' load test data '''
        self.response_text = open('./testing.html', 'r').read()

    def get_offers(self):
        ''' get offer data '''

        soup = BeautifulSoup(str(self.response_text), 'html.parser')
        self.offers = soup.find_all(
            name=self.selectors['offer']['type'], 
            attrs={self.selectors['offer']['key']: re.compile(self.selectors['offer']['value'])}
        )
        
        for index, offer in enumerate(self.offers):
            # pd.concat([self.offer_data, Offer(offer, self.selectors).output_data()], axis=0)
            current = Offer(offer, self.selectors)
            self.offer_data.loc[index] = current.output_data()

    def output_offers(self):
        ''' return result '''
        return self.offer_data


class Output(object):
    ''' output object for browser '''

    def __init__(self, filename, input_data):
        self.filename = filename
        self.data = input_data

    def write_output(self):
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

def main():
    data = RealEstate(site_name='imotbg')
    data.load_json()
    # data.get_html()
    # data.save_html()
    data.get_test()
    data.get_offers()
    results = data.output_offers()
    # print(results.loc[:, 'image'])

    output = Output('results.html', results)
    output.write_output()

if __name__ == '__main__':
    main()
