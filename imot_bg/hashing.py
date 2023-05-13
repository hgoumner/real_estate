'''
Hash functions
'''

# os
import os

# hashing
from hashlib import sha1


def load_hash_file(filename):
    ''' load offers from hash file '''

    if not os.path.isfile(filename):
        with open(filename, 'w') as f:
            f.write('')

    try:
        with open(filename, 'r') as f:
            text = f.readlines()

        text = [hash.strip('\n') for hash in text]

        return text
    except Exception as e:
        print(e)


def write_hash_file(hash_data):
    ''' write/append new offers to hash file '''

    with open('hashes.txt', 'a') as f:
        for hash in hash_data:
            f.write(hash + '\n')

    print('Saving hash data completed')


def create_hash(item):
    ''' create sha1 hash for each offer '''

    full_string = ' '.join([str(e) for e in item])

    return sha1(full_string.encode()).hexdigest()


def check_hash(hash, reference):
    ''' check if offer has already been shown '''

    if reference:
        if hash in reference:
            return True
    return False
