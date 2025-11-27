#!/usr/bin/env python3
import time
from cyvcf2 import VCF
import pymongo
import multiprocessing as mp

VCF_PATH = "/home/hp/Desktop/databases/GCF_000001405.40.gz"

class VcfReader:
    def __init__(self, vcf_path=VCF_PATH):
        self.vcf_path = vcf_path
        self.client = pymongo.MongoClient("mongodb://localhost:27017/")
        self.db = self.client["dbsnp"]
        self.collection = self.db["snp"]

    def _insert_batch(self, batch):
        """Runs in a separate process -> memory freed after exit."""
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        db = client["dbsnp"]
        col = db["snp"]
        col.insert_many(batch)

    def export_data(self):
        vcf_reader = VCF(self.vcf_path)
        records = []
        counter = 0
        start = time.time()

        for index, rec in enumerate(vcf_reader):

            doc = {
                'chrom': rec.CHROM,
                'pos': int(rec.POS),
                'ID': rec.ID,
                'ref': rec.REF,
                'alt': ','.join(rec.ALT)
            }
            info = {i: j for i, j in rec.INFO}
            data = {**doc, **info}

            records.append(data)

            if len(records) == 200000:
                batch = records
                records = []       # free Python references

                # spawn worker -> memory released when worker exits
                p = mp.Process(target=self._insert_batch, args=(batch,))
                p.start()
                p.join()

                counter += len(batch)
                print(f"{counter} records exported... memory released")

        # final batch
        if records:
            p = mp.Process(target=self._insert_batch, args=(records,))
            p.start()
            p.join()
            counter += len(records)

        end = time.time()
        print(f"Finished: {counter} records exported in {end-start:.2f}s")


# #!/usr/bin/env python3
# import time
# from cyvcf2 import VCF
# import pymongo
#
# VCF_PATH = "/home/hp/Desktop/databases/GCF_000001405.40.gz"
# # adjust to your machine / Mongo capacity
#
# # client = pymongo.MongoClient("mongodb://localhost:27017/")
# # db = client["dbsnp"]
# # collection = db["snp"]
#
# class VcfReader:
#     def __init__(self, vcf_path=VCF_PATH):
#         self.vcf_path = vcf_path
#         self.client = pymongo.MongoClient("mongodb://localhost:27017/")
#         self.db = self.client["dbsnp"]
#         self.collection = self.db["snp"]
#
#     def export_data(self):
#         vcf_reader = VCF(self.vcf_path)
#         records = []
#         counter = 0
#         start = time.time()
#         for index, rec in enumerate(vcf_reader):
#             doc = {
#                 'chrom': rec.CHROM,
#                 'pos': int(rec.POS),
#                 'ID': rec.ID,
#                 'ref': rec.REF,
#                 'alt': ','.join(rec.ALT)
#             }
#             info = {i:j for i,j in rec.INFO}
#             data = {**doc, **info}
#             if len(records) == 200000:
#                 start_time = time.time()
#                 self.collection.insert_many(records)
#                 counter += 200000
#                 records = []
#                 end_time = time.time()
#                 print(f'{counter} records exported into the database in {end_time - start_time} time...')
#
#             records.append(data)
#         self.collection.insert_many(records)
#         end = time.time()
#         print(f'{counter} records exported into the database {end-start} time...')
#
if __name__ == '__main__':
    vcf = VcfReader()
    vcf.export_data()
