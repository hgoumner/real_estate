'''
Scraper classes
'''

# import modules

# JSON
import json

# scraping
from bs4 import BeautifulSoup
import re

# data collection
import pandas as pd
from numpy import NaN

# html processing
from html_processing import Response

# hashing
from hashing import check_hash, create_hash, load_hash_file, write_hash_file


class BaseOffer(object):

    def __init__(self, soup, selectors):
        ''' constructor '''

        self.offer     = soup
        self.selectors = selectors
        self.output    = pd.DataFrame()
        self.hashes    = ''

    def load_hashes(self):
        self.hashes = load_hash_file('hashes.txt')

    def output_data(self):
        ''' return output '''

        return self.output

    def __repr__(self):
        ''' return offer raw data '''
        return self.offer


class Offer_IMOTBG(BaseOffer):
    ''' offer data '''

    def __init__(self, soup, selectors):
        ''' constructor '''

        super().__init__(soup, selectors)
        self.load_hashes()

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
                price    = round(int(price)/1.95583)
                currency = '€'
        except:
            price    = NaN
            currency = NaN
        try:
            location = self.offer.find(
                name=self.selectors['location']['type'],
                attrs={self.selectors['location']['key']: self.selectors['location']['value']}
            ).get_text()
            city_town_name = location.split(', ')[0]
            province       = location.split(', ')[1].split()[1]
            city_town      = '<a href="https://www.google.com/maps?q=' + ' '.join([city_town_name, province, 'България']).replace(' ', '%20') + '">' + city_town_name + '</a>'
        except:
            city_town = NaN
            province  = NaN
        try:
            self.link = 'https:' + self.offer.find(
                name=self.selectors['link']['type'],
                attrs={self.selectors['link']['key']: self.selectors['link']['value']}
            ).get('href')
        except:
            self.link = NaN
        try:
            image_url = 'https:' + self.offer.find(
                name=self.selectors['image']['type'],
                attrs={self.selectors['image']['key']: re.compile(self.selectors['image']['value'])}
            ).get('src')
            image = '<a href="' + self.link + '"><img src="' + image_url + '" height=\"100\" border=\"0\"></a>'
        except:
            image = NaN

        lot, yard, gas, power, year, _ = self.get_details(self.link)
        price_per_m2 = round(int(price) / lot, 2)

        prelim = [image, int(price), price_per_m2, city_town, province, lot, yard, gas, power, year]

        # hash
        hash = create_hash(prelim)

        if check_hash(hash, self.hashes):
            pass
        else:
            prelim.append(hash)
            self.output = prelim

    def get_details(self, link):
        ''' obtain details from offer page '''
        if link:
            text = Response(link).output_response()
            details = BeautifulSoup(str(text), 'html.parser')
            params  = details.find(
                name=self.selectors['details']['params']['type'],
                attrs={self.selectors['details']['params']['key']: self.selectors['details']['params']['value']}
            )
            lot   = NaN
            yard  = NaN
            gas   = NaN
            power = NaN
            year  = NaN
            for div in params.find_all('div'):
                if 'Площ' in div.get_text():
                    try:
                        lot = int(div.get_text().split()[1])
                    except:
                        pass
                elif 'Двор' in div.get_text():
                    try:
                        yard = int(div.get_text().split()[1])
                    except:
                        pass
                elif 'Строителство' in div.get_text():
                    try:
                        year = ' '.join(div.get_text().split()[1:])
                    except:
                        pass
                elif 'Газ' in div.get_text():
                    try:
                        gas = div.get_text()
                    except:
                        pass
                elif 'ТЕЦ' in div.get_text():
                    try:
                        power = div.get_text()
                    except:
                        pass
            try:
                description = details.find(name=self.selectors['details']['description']['type'],
                                           attrs={self.selectors['details']['description']['key']: self.selectors['details']['description']['value']}).get_text()
            except:
                description = NaN

        return lot, yard, gas, power, year, description


class RealEstate(object):
    ''' class containing all offer data '''

    def __init__(self, site_name='imotbg'):
        ''' constructor '''

        self.site_name  = site_name
        self.offer_data = pd.DataFrame(columns=['image', 'price', 'price/m2', 'city/town', 'province', 'lot', 'yard', 'gas', 'power', 'year/type', 'hash'])

    def load_json(self):
        ''' load site tags '''

        try:
            with open('./site_data.json', 'r') as f:
                self.site_info = json.load(f)

            self.url       = self.site_info[self.site_name]['start_url']
            self.selectors = self.site_info[self.site_name]['selectors']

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

        # get number of pages to parse
        pages = soup.find_all(
            name=self.site_info[self.site_name]['pages']['type'],
            attrs={self.site_info[self.site_name]['pages']['key']: self.site_info[self.site_name]['pages']['value']}
        )
        links = set()
        links.add(self.url)
        for page in pages:
            links.add('https:' + page['href'])
        links = sorted(links)

        offer_count = 0
        # loop through pages
        for i, link in enumerate(links):
            if (i == 0):
                soup = soup
            else:
                soup = BeautifulSoup(str(Response(link).output_response()), 'html.parser')

            print(f'Page {i+1}')
            # get offers and loop through them
            self.offers = soup.find_all(
                name=self.selectors['offer']['type'],
                attrs={self.selectors['offer']['key']: re.compile(self.selectors['offer']['value'])}
            )
            print(f'Offers: {len(self.offers)}')
            for offer in self.offers:
                # pd.concat([self.offer_data, Offer(offer, self.selectors).output_data()], axis=0)
                current = Offer_IMOTBG(offer, self.selectors)
                current.get_offer_data()
                current_data = current.output_data()

                if current_data:
                    self.offer_data.loc[offer_count] = current_data

                offer_count += 1
            offer_count += 1

    def prepare_output(self):
        ''' data formatting '''

        self.offer_data.loc[:, 'price'] = self.offer_data['price'].map('{:,.0f}'.format)# + ' €'
        write_hash_file(self.offer_data['hash'])

    def output_offers(self):
        ''' return result '''

        self.prepare_output()

        return self.offer_data

    def print_stats(self):
        ''' print statisticts '''

        self.offer_data['price'] = pd.to_numeric(self.offer_data['price'])
        print(self.offer_data[['price', 'price/m2', 'lot', 'yard']].describe())
