#!/usr/bin/env python3
"""Hammer Miner calculators. Pure functions + CLI. No network access.
Inputs such as network difficulty, price and tariffs must be supplied by the
operator from a live source (e.g. mempool.space); nothing here is hard-coded
market data.
"""
import argparse, math

TWO32 = 2 ** 32

def efficiency_j_per_th(wall_w, th_s):
    return wall_w / th_s

def daily_kwh(watts, hours=24.0):
    return watts / 1000.0 * hours

def daily_cost(watts, tariff_per_kwh, hours=24.0):
    return daily_kwh(watts, hours) * tariff_per_kwh

def network_hashrate_hs(difficulty):
    """Expected network hashrate (H/s) implied by difficulty (600 s target)."""
    return difficulty * TWO32 / 600.0

def expected_blocks_solo(hashrate_hs, seconds, difficulty):
    return hashrate_hs * seconds / (difficulty * TWO32)

def p_at_least_one(expected_blocks):
    return 1.0 - math.exp(-expected_blocks)

def expected_daily_btc_pooled(hashrate_hs, network_hs, block_reward_btc,
                              pool_fee=0.0, blocks_per_day=144.0):
    return hashrate_hs / network_hs * blocks_per_day * block_reward_btc * (1 - pool_fee)

def breakeven_tariff(daily_reward_fiat, watts, hours=24.0):
    return daily_reward_fiat / daily_kwh(watts, hours)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--th", type=float, required=True, help="hashrate TH/s")
    ap.add_argument("--watts", type=float, required=True, help="MEASURED wall watts")
    ap.add_argument("--difficulty", type=float, required=True, help="network difficulty (raw number)")
    ap.add_argument("--reward", type=float, default=3.125, help="BTC per block incl. fees; verify subsidy for height")
    ap.add_argument("--fee", type=float, default=0.0, help="pool fee fraction")
    ap.add_argument("--tariff", type=float, default=None, help="currency/kWh")
    a = ap.parse_args()
    hs = a.th * 1e12
    print(f"Efficiency: {efficiency_j_per_th(a.watts, a.th):.2f} J/TH")
    print(f"Energy: {daily_kwh(a.watts):.3f} kWh/day")
    if a.tariff is not None:
        print(f"Electricity: {daily_cost(a.watts, a.tariff):.3f} /day")
    eb = expected_blocks_solo(hs, 86400, a.difficulty)
    print(f"Solo: expected blocks/day {eb:.3e}; P(>=1 in 1 yr) {p_at_least_one(eb*365):.4%}")
    net = network_hashrate_hs(a.difficulty)
    d = expected_daily_btc_pooled(hs, net, a.reward, a.fee)
    print(f"Pooled expected: {d:.8f} BTC/day (network {net/1e18:.1f} EH/s implied)")

if __name__ == "__main__":
    main()
