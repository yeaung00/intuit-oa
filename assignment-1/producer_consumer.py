from threading import Thread, Condition
from collections import deque
import time
import random

# Shared resources
shared_queue = deque() 
MAX_QUEUE_SIZE = 5
condition = Condition()
POISON_PILL = "STOP"

# 1. Source Container (Data to be processed)
source_container = [i for i in range(1, 21)] # 20 items to process
# 2. Destination Container (Where results are stored)
destination_container = []

class ProducerThread(Thread):
    def run(self):
        global shared_queue, source_container
        
        while True:
            condition.acquire()
            
            # Stop condition logic remains the same
            if not source_container:
                # Wait for space to send the Poison Pill if needed
                while len(shared_queue) == MAX_QUEUE_SIZE:
                    condition.wait()
                shared_queue.append(POISON_PILL)
                print(">> Source empty. Producer sent Poison Pill.")
                condition.notify()
                condition.release()
                break

            # Block if queue is full
            if len(shared_queue) == MAX_QUEUE_SIZE:
                print("Queue full, producer is waiting")
                condition.wait()
            
            # Read from Source Container and append to queue
            item = source_container.pop(0)
            shared_queue.append(item) 
            print(f"Produced: {item} (Remaining in source: {len(source_container)})")
            
            condition.notify()
            condition.release()
            time.sleep(random.uniform(0.1, 0.3))

class ConsumerThread(Thread):
    def run(self):
        global shared_queue, destination_container
        while True:
            condition.acquire()
            
            # Block if queue is empty
            while not shared_queue:
                print("Queue empty, consumer is waiting")
                condition.wait()
            
            item = shared_queue.popleft() 
            
            if item == POISON_PILL:
                print(">> Consumer caught Poison Pill. Exiting.")
                condition.notify()
                condition.release()
                break
            
            # Store in Destination Container
            destination_container.append(item)
            print(f"Consumed: {item} (Total stored: {len(destination_container)})")
            
            condition.notify()
            condition.release()
            time.sleep(random.uniform(0.1, 0.5))

def main():
    producer = ProducerThread()
    consumer = ConsumerThread()
    
    producer.start()
    consumer.start()
    
    producer.join()
    consumer.join()
    
    # Verification
    print(f"\n--- Final Verification ---")
    print(f"Source Container Empty? {len(source_container) == 0}")
    print(f"Destination Container Items: {len(destination_container)}")
    print(f"Correct Count? {len(destination_container) == 20}")

if __name__ == "__main__":
    main()