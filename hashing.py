import imagehash

def get_hash(image):
    image = image.convert("RGB")
    return imagehash.average_hash(image)

def compare_hashes(hash1, hash2, threshold=5):
    diff = hash1 - hash2
    return diff <= threshold, diff