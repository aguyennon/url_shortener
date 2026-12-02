import hashlib



def naive_shard(key, num_shards):
    return key % num_shards


def count_moved(keys, before, after):
    moved = 0
    for key in keys:
        if before[key] != after[key]:
            moved += 1

    return moved


def stable_hash(value):
    digest = hashlib.md5(str(value).encode()).hexdigest()  # text in, 32 hex characters out
    return int(digest, 16)                                 # read those hex characters as one big integer


class HashRing:

    def __init__(self, vnodes):
        self.ring = [] # will hold (position, name) tuples
        self.nvodes = vnodes


    
    def add_shard(self, name):
        position = stable_hash(name) # since stable hash outputs a number when entered a string (ex: A = 345)
        for i in range(self.nvodes):
            label = f"{name}#{i}" # so that the same name 100 times holds diff positions clearly
            position = stable_hash(label)
            self.ring.append((position, name)) # append tuple to list
            
        self.ring.sort() # sorts list


    def get_shard(self, key):
        key_position = stable_hash(key)
        lo = 0 # set minimum
        hi = len(self.ring) # set maximum, itll only ever be as high as the length of the list

        while lo < hi:
            mid = (lo + hi) // 2
            if self.ring[mid][0] < key_position:
                lo = mid + 1
            else:
                hi = mid
        if lo == len(self.ring):
            lo = 0
        
        return self.ring[lo][1] # to take name out of tuple since pos = 0, name = 1




if __name__ == "__main__":
    keys = list(range(10000))

    before = {}
    for key in keys:
        before[key] = naive_shard(key, 3)

    after = {}
    for key in keys:
        after[key] = naive_shard(key, 4)


    moved = count_moved(keys, before, after)
    #print(moved, moved / len(keys) * 100)
    #print(stable_hash("A") % 1000)

    hr = HashRing(100)
    hr.add_shard("A")
    hr.add_shard("B")
    hr.add_shard("C")

    for key in keys:
        before[key] = hr.get_shard(key)

    hr.add_shard("D")
    for key in keys:
        after[key] = hr.get_shard(key)
        
    
    print(count_moved(keys, before, after))


    



