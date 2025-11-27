import pymongo
import time


def subs(n):
    s = []
    for i in n:
        s += str(i)
    return s



class LOCATE:
    def __init__(self, data_dict, output=False):
        self.data_dict = data_dict
        self.output = output
        self.client = pymongo.MongoClient("mongodb://localhost:27017/")
        self.db = self.client.dbsnp
        self.collection = self.db.snp

    def subs(self, n):
        s =[]
        for i in n:
            s += str(i)
        return s

    def fetch_data(self, upstream, downstream):
        """will create the file only after user provide the output file name i.e. filename.tsv"""
        out = open(self.output, 'w')
        header = ['CHROM', 'POS', 'REF', 'ALT', 'ID', 'FREQ']
        print(*header, sep='\t', file=out)

        start = time.time()
        for key, value in self.data_dict.items():   #dictionary with chr as key and value as location
            print(f'fetching records for chromosome: {key} and locaiton: {value}', end='\r')

            # apply iteration for up and down stream range based on given location
            for i in range(value - int(upstream), value + int(downstream)):
                records = self.collection.find_one({'chrom': str(key),'pos': i})

                if records:
                    # check for the FREQ column in the fetch record
                    freq = records['FREQ'] if 'FREQ' in records else None

                    a = [records['chrom'], records['pos'], records['ref'], records['alt'], records['ID'], freq]
                    print(a)

                    if self.output:
                        print(*a, sep='\t', file=out)

        end = time.time()
        print(f'Total time is take {end-start} seconds')
        if self.output:
            out.close()




if __name__ == "__main__":
    loc_data = {
                    'NC_000007.14': 117559591,
                    # 'NC_000011.10': 5227002,
                    # 'NC_000013.11': 20189547,
                    # 'NC_000001.11': 179557079,
                    # 'NC_000003.12': 15645186,
                    # 'NC_000005.10': 112821953
                }

    fetch = LOCATE(loc_data)
    fetch.fetch_data('5000000', '5000000')



