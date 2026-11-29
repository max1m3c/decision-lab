d <- read.csv("studies/01_genai_repricing/results/car_by_industry.csv")
summary(lm(car_0_20 ~ beta_mkt, data = d))