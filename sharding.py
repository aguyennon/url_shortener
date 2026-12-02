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

    def __init__(self):
        self.ring = [] # will hold (position, name) tuples

    
    def add_shard(self, name):
        position = stable_hash(name) # since stable hash outputs a number when entered a string (ex: A = 345)
        names_position = (position, name)
        self.ring.append(names_position) # append tuple to list
        self.ring.sort() # sorts list


    def get_shard(self, key):
        key_position = stable_hash(key)
        for (position, name) in self.ring:
            if position >= key_position: # search for the first tuple's position that is greater than the key's position
                return name # if found, return its name
        return self.ring[0][1] # or else, return the first tuple's name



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

    hr = HashRing()
    hr.add_shard("A")
    hr.add_shard("B")
    hr.add_shard("C")
    for key in keys:
        before[key] = hr.get_shard(key)

    hr.add_shard("D")
    for key in keys:
        after[key] = hr.get_shard(key)
    
    print(count_moved(keys, before, after))


    



