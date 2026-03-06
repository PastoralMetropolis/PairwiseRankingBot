import math

q = 0.0057565
q_squared = q * q


def match_result(rating1, rd, rating2, rdi, s):
    return (r_prime(rd, rdi, rating1, rating2, s), rd_prime(rd, rdi, rating1, rating2), r_prime(rdi, rd, rating2, rating1, 1-s), rd_prime(rdi, rd, rating2, rating1))


def r_prime(rd, rdi, rating1, rating2, s):
    return rating1 + (q/(1 / (rd * rd) + 1 / (d_squared(rdi, rating1, rating2)))) * g_of_rd(rdi) * (
                s - E(rdi, rating1, rating2))


def rd_prime(rd, rdi, rating1, rating2):
    return rd-math.sqrt(1 / (1 / (rd * rd) + (1 / (d_squared(rdi, rating1, rating2)))))


def g_of_rd(deviation):
    return 1 / (math.sqrt(1 + (3 * q_squared * deviation * deviation) / (math.pi * math.pi)))


def E(deviation, rating1, rating2):
    return 1 / (1 + math.pow(10, -g_of_rd(deviation) * (rating1 - rating2) / 400))


def d_squared(deviation, rating1, rating2):
    return 1 / (q_squared * math.pow(g_of_rd(deviation), 2) * E(deviation, rating1, rating2) * (
                1 - E(deviation, rating1, rating2)))


def expected_outcome(rating1, rd, rating2, rdi):
    return 1 / (1 + math.pow(10, -g_of_rd(math.sqrt(rd*rd+rdi*rdi)) * (rating1 - rating2) / 400))
