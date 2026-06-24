"""
BIP46 test vectors for the Fidelity Bond standard
Code generating these test vectors can be found here:
https://github.com/chris-belcher/timelocked-addresses-fidelity-bond-bip-testvectors
"""

network = "mainnet"
mnemonic = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)
rootpriv = (
    "xprv9s21ZrQH143K3GJpoapnV8SFfukcVBSfeCficPSGfubmSFDxo1kuHnLisriDv"
    "SnRRuL2Qrg5ggqHKNVpxR86QEC8w35uxmGoggxtQTPvfUu"
)
rootpub = (
    "xpub661MyMwAqRbcFkPHucMnrGNzDwb6teAX1RbKQmqtEF8kK3Z7LZ59qafCjB9eC"
    "RLiTVG3uxBxgKvRgbubRhqSKXnGGb1aoaqLrpMBDrVxga8"
)

# First timelocked address = m/84'/0'/0'/2/0
first_derived_private_key = "L2tQBEdhC48YLeEWNg3e4msk94iKfyVa9hdfzRwUERabZ53TfH3d"
first_derived_public_key = (
    "02a1b09f93073c63f205086440898141c0c3c6d24f69a18db608224bcf143fa011"
)
first_unix_locktime = 1577836800
first_string_locktime = "2020-01-01 00:00:00"
first_redeemscript = (
    "0400e10b5eb1752102a1b09f93073c63f205086440898141c0c3c6d24f69a18db608224bcf143fa011ac"
)
first_script_pubkey = (
    "0020bdee9515359fc9df912318523b4cd22f1c0b5410232dc943be73f9f4f07e39ad"
)
first_address = "bc1qhhhf29f4nlyalyfrrpfrknxj9uwqk4qsyvkujsa7w0ulfur78xkspsqn84"

# Test certificate using the first timelocked address
# Note that as signatures contains a random nonce, it might not be exactly the same
# when your code generates it p2pkh address is the p2pkh address corresponding to the
# derived public key, it can be used to verify the message signature in any wallet that
# supports Verify Message. As mentioned before, it is more important for implementors of
# this standard to support signing such messages, not verifying them
first_message = (
    "fidelity-bond-cert|020000000000000000000000000000000000000000000000000000000000000001|375"
)

first_address = "bc1qhhhf29f4nlyalyfrrpfrknxj9uwqk4qsyvkujsa7w0ulfur78xkspsqn84"
first_p2pkh_address = "16vmiGpY1rEaYnpGgtG7FZgr2uFCpeDgV6"
first_signature = (
    "H2b/90XcKnIU/D1nSCPhk8OcxrHebMCr4Ok2d2yDnbKDTSThNsNKA64CT4v2kt+xA1JmGRG/dMnUUH1kKqCVSHo="
)

# 2nd timelocked address = m/84'/0'/0'/2/1
second_derived_private_key = "KxctaFBzetyc9KXeUr6jxESCZiCEXRuwnQMw7h7hroP6MqnWN6Pf"
second_derived_public_key = (
    "02599f6db8b33265a44200fef0be79c927398ed0b46c6a82fa6ddaa5be2714002d"
)
second_unix_locktime = 1580515200
second_string_locktime = "2020-02-01 00:00:00"
second_redeemscript = (
    "0480bf345eb1752102599f6db8b33265a44200fef0be79c927398ed0b46c6a82fa6ddaa5be2714002dac"
)
second_script_pubkey = (
    "0020b8f898643991608524ed04e0c6779f632a57f1ffa3a3a306cd81432c5533e9ae"
)
second_address = "bc1qhrufsepej9sg2f8dqnsvvaulvv490u0l5w36xpkds9pjc4fnaxhq7pcm4h"

# timelocked address after the year 2038 = m/84'/0'/0'/2/240
third_derived_private_key = "L3SYqae23ZoDDcyEA8rRBK83h1MDqxaDG57imMc9FUx1J8o9anQe"
third_derived_public_key = (
    "03ec8067418537bbb52d5d3e64e2868e67635c33cfeadeb9a46199f89ebfaab226"
)
third_unix_locktime = 2208988800
third_string_locktime = "2040-01-01 00:00:00"
third_redeemscript = (
    "05807eaa8300b1752103ec8067418537bbb52d5d3e64e2868e67635c33cfeadeb9a46199f89ebfaab226ac"
)
third_script_pubkey = (
    "0020e7de0ad2720ae1d6cc9b6ad91af57eb74646762cf594c91c18f6d5e7a873635a"
)
third_address = "bc1qul0q45njptsadnymdtv34at7karyva3v7k2vj8qc7m2702rnvddq0z20u5"

# last timelocked address = m/84'/0'/0'/2/959
last_derived_private_key = "L5Z9DDMnj5RZMyyPiQLCvN48Xt7GGmev6cjvJXD8uz5EqiY8trNJ"
last_derived_public_key = (
    "0308c5751121b1ae5c973cdc7071312f6fc10ab864262f0cbd8134f056166e50f3"
)
last_unix_locktime = 4099766400
last_string_locktime = "2099-12-01 00:00:00"
last_redeemscript = (
    "0580785df400b175210308c5751121b1ae5c973cdc7071312f6fc10ab864262f0cbd8134f056166e50f3ac"
)
last_script_pubkey = (
    "0020803268e042008737cf439748cbb5a4449e311da9aa64ae3ac56d84d059654f85"
)
last_address = "bc1qsqex3czzqzrn0n6rjayvhddygj0rz8df4fj2uwk9dkzdqkt9f7zs5c493u"

# Testnet timelocked addresses derived from the same mnemonic.
testnet_network = "testnet"

# First testnet timelocked address = m/84'/1'/0'/2/0
testnet_first_derived_private_key = (
    "L5AJXrRp541h6Cs6Hp85xxQqxSc8nmTAAv2D5zjihjyEiJhSkHhP"
)
testnet_first_derived_public_key = (
    "02d45176146a71dbe2623747898759c2dd1eaf5a6c6a7d9139ffed0a20e54bff22"
)
testnet_first_redeemscript = (
    "0400e10b5eb1752102d45176146a71dbe2623747898759c2dd1eaf5a6c6a7d9139ffed0a20e54bff22ac"
)
testnet_first_script_pubkey = (
    "0020f3ba38ff9004722d4623109360fa9c9a70818018e1df0405f9ffee36b2c235e9"
)
testnet_first_address = "tb1q7war3lusq3ez633rzzfkp75unfcgrqqcu80sgp0ellhrdvkzxh5srftzav"

# Second testnet timelocked address = m/84'/1'/0'/2/1
testnet_second_derived_private_key = (
    "KwFfr856iTXxSf8fuT3qPXupvTJ69f2dJnWgk8htERKncTz61Upe"
)
testnet_second_derived_public_key = (
    "025194c4eb35cb4a71632be8ccb57bd4d68195fe86e35cbd6258dae17d44fecdd0"
)
testnet_second_redeemscript = (
    "0480bf345eb17521025194c4eb35cb4a71632be8ccb57bd4d68195fe86e35cbd6258dae17d44fecdd0ac"
)
testnet_second_script_pubkey = (
    "00201fcae35b963179e28ffb8d273f1c37f1ed03553ca402a678cdbe40bd466f5f6b"
)
testnet_second_address = (
    "tb1qrl9wxkukx9u79rlm35nn78ph78ksx4fu5sp2v7xdheqt63n0ta4spml5ux"
)

# Testnet timelocked address after the year 2038 = m/84'/1'/0'/2/240
testnet_third_derived_private_key = (
    "L4u8WHpSZQannZVpsfLw3BH2P4MgMSBWw6rL9kAH9YLCvow72hjQ"
)
testnet_third_derived_public_key = (
    "020bb71ecf99ab2289d16dc0b8b1cb4c51699db38a215bbb212d1a2b30d07b8806"
)
testnet_third_redeemscript = (
    "05807eaa8300b17521020bb71ecf99ab2289d16dc0b8b1cb4c51699db38a215bbb212d1a2b30d07b8806ac"
)
testnet_third_script_pubkey = (
    "00209db8264658b60cd299b364331d195bd13f8457a04776a436ab5e8e5b56a95eb2"
)
testnet_third_address = "tb1qnkuzv3jckcxd9xdnvse36x2m6ylcg4aqgam2gd4tt689k44ft6eq526xlk"

# Last testnet timelocked address = m/84'/1'/0'/2/959
testnet_last_derived_private_key = (
    "L3dACHrvpfEYjXasyUycosvxDvdYoMJ6TmR5cxQfRnKgK65psMZj"
)
testnet_last_derived_public_key = (
    "02c35b1edae1fea52a619f69a8a7daf4172937fac18bd889c79591b034e6d60547"
)
testnet_last_redeemscript = (
    "0580785df400b1752102c35b1edae1fea52a619f69a8a7daf4172937fac18bd889c79591b034e6d60547ac"
)
testnet_last_script_pubkey = (
    "0020d0ff8b4c2bd82e9ab94f2a8eb08b413549e7974f413816bd45c7986f59b272de"
)
testnet_last_address = "tb1q6rlcknptmqhf4w20928tpz6px4y70960gyupd029c7vx7kdjwt0qcressz"

# Regtest timelocked addresses derived from the same mnemonic.
# Regtest uses coin_type=1 (same as testnet), so keys and redeemscripts are
# identical to testnet — only the bech32 HRP differs (bcrt vs tb).
regtest_network = "regtest"

# First regtest timelocked address = m/84'/1'/0'/2/0
regtest_first_derived_private_key = testnet_first_derived_private_key
regtest_first_derived_public_key = testnet_first_derived_public_key
regtest_first_redeemscript = testnet_first_redeemscript
regtest_first_script_pubkey = testnet_first_script_pubkey
regtest_first_address = (
    "bcrt1q7war3lusq3ez633rzzfkp75unfcgrqqcu80sgp0ellhrdvkzxh5swspygk"
)

# Second regtest timelocked address = m/84'/1'/0'/2/1
regtest_second_derived_private_key = testnet_second_derived_private_key
regtest_second_derived_public_key = testnet_second_derived_public_key
regtest_second_redeemscript = testnet_second_redeemscript
regtest_second_script_pubkey = testnet_second_script_pubkey
regtest_second_address = (
    "bcrt1qrl9wxkukx9u79rlm35nn78ph78ksx4fu5sp2v7xdheqt63n0ta4svz4jfu"
)

# Regtest timelocked address after the year 2038 = m/84'/1'/0'/2/240
regtest_third_derived_private_key = testnet_third_derived_private_key
regtest_third_derived_public_key = testnet_third_derived_public_key
regtest_third_redeemscript = testnet_third_redeemscript
regtest_third_script_pubkey = testnet_third_script_pubkey
regtest_third_address = (
    "bcrt1qnkuzv3jckcxd9xdnvse36x2m6ylcg4aqgam2gd4tt689k44ft6eqensq2v"
)

# Last regtest timelocked address = m/84'/1'/0'/2/959
regtest_last_derived_private_key = testnet_last_derived_private_key
regtest_last_derived_public_key = testnet_last_derived_public_key
regtest_last_redeemscript = testnet_last_redeemscript
regtest_last_script_pubkey = testnet_last_script_pubkey
regtest_last_address = (
    "bcrt1q6rlcknptmqhf4w20928tpz6px4y70960gyupd029c7vx7kdjwt0q46nk9c"
)

# Test certificate and endpoint signing using the first
# timelocked address = m/84'/0'/0'/2/0 (see above)
# first_bond_private_key = "L2tQBEdhC48YLeEWNg3e4msk94iKfyVa9hdfzRwUERabZ53TfH3d"
# first_bond_p2pkh_address = "16vmiGpY1rEaYnpGgtG7FZgr2uFCpeDgV6"

first_certificate_private_key = "KyZpNDKnfs94vbrwhJneDi77V6jF64PWPF8x5cdJb8ifgg2DUc9d"
first_certificate_public_key = (
    "0330d54fd0dd420a6e5f8d3624f5f3482cae350f79d5f0753bf5beef9c2d91af3c"
)
first_certificate_p2pkh_address = "1JaUQDVNRdhfNsVncGkXedaPSM5Gc54Hso"

first_certificate_message = (
    "fidelity-bond-cert|0330d54fd0dd420a6e5f8d3624f5f3482cae350f79d5f0753bf5beef9c2d91af3c|375"
)
first_certificate_message_hash = (
    "0bf60ceb8c54f310460710ce2f782d4f9e53fdfd4e9230032e53fb814a6ee176"
)
first_certificate_signature = (
    "INOP3cB9UW7F1e1Aglj8rI9QhnyxmgWDEPt+nOMvl7hJJne7rH/KCNDYvLiqNuB9qWaWUojutjRsgPJrvyDQ+0Y="
)

# example endpoint signing two IRC nicknames (used in JoinMarket)
first_endpoint_message = "J54LS6YyJPoseqFS|J55VZ6U6ZyFDNeuv"
first_endpoint_signature = (
    "H18WE4MugDNoWZIf9jU0njhQptdUyBDUf7lToG9bpMKmeJK0lOoABaDs5bKnohSuZ0e9gnSco5OL9lXdKU7gP5E="
)
