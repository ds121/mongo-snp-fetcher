from fetch_location import LOCATE

def fetch_records(chr_loc, upstream, downstream):
    loc = LOCATE(chr_loc)
    loc.fetch_data(upstream, downstream)



if __name__ == '__main__':
    loc_data = {
        'NC_000007.14': 117559591,
        'NC_000011.10': 5227002,
        # 'NC_000013.11': 20189547,
        # 'NC_000001.11': 179557079,
        # 'NC_000003.12': 15645186,
        # 'NC_000005.10': 112821953
    }
    fetch_records(loc_data, 500, 500)

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
