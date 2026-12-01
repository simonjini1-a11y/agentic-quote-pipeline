"""
Runs a handful of fictional sample emails through the pipeline so you can
see the routing decisions without needing any real system behind it.
"""

from pipeline import QuotePipeline

SAMPLE_EMAILS = [
    ("alice@buyer-co.example", "Hi, please send a quote for 10x ACM-100 and 2 units of ACM-300. Thanks!"),
    ("alice@buyer-co.example", "Hi, please send a quote for 10x ACM-100 and 2 units of ACM-300. Thanks!"),
    ("bob@othercustomer.example", "not totally sure which model, maybe the ACM-999? whatever's cheapest"),
    ("carol@thirdcompany.example", "5 of ACM-450 for our Q1 order"),
]

if __name__ == "__main__":
    pipeline = QuotePipeline()
    for sender, body in SAMPLE_EMAILS:
        result = pipeline.process_request(sender, body)
        print(f"  -> {sender}: {result.status} ({result.reason or result.doc_entry})\n")
