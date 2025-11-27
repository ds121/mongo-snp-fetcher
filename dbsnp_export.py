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



if __name__ == '__main__':
    vcf = VcfReader()
    vcf.export_data()
