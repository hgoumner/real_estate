#!/home/hristo/miniconda3/envs/jobsearch/bin/python
'''
Scraper for real estate data
'''

# import modules
from html_processing import Output
from scraping        import RealEstate


def main():

    # Create data object
    data = RealEstate(site_name='imotbg')
    data.load_json()
    data.get_html()
    # data.save_html()
    # data.get_test()
    data.get_offers()

    # print stats and get results
    data.print_stats()
    results = data.output_offers()

    # create and store result output as html file
    output = Output('results.html', results)
    output.write_output()


if __name__ == '__main__':
    main()
