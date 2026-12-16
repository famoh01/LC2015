-- Fam Hawaii: แก้ราคาร้านแคชที่ผิด (ตรงกับ Data/catalog.lod ฝั่งไคลเอนต์) รันซ้ำได้
UPDATE t_catalog SET a_cash=2500 WHERE a_ctid=205; -- เดิม 1
UPDATE t_catalog SET a_cash=3000 WHERE a_ctid=349; -- เดิม 100000000
UPDATE t_catalog SET a_cash=500 WHERE a_ctid=551; -- เดิม 0
UPDATE t_catalog SET a_cash=1000 WHERE a_ctid=552; -- เดิม 0
UPDATE t_catalog SET a_cash=2000 WHERE a_ctid=822; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=880; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=881; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=882; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=883; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=884; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=885; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=886; -- เดิม 0
UPDATE t_catalog SET a_cash=1500 WHERE a_ctid=898; -- เดิม 10
