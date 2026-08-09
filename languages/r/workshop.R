# R workshop

# A. General - Quick Commands

# 1. q() 
# 2. control-c
# 3. apropos('some topic')
# 4. help(command)
# 5. ?command

# B. Data - Create / Import

age <- c(26, 29, 55, 23, 18, 10)
gender <- c("m", "f", "m", "m", "f", "f")
weight <- c(160, 110, 220, 150, 90, 100)
major <- c('ling', 'comm', 'comm', 'ling', 'ling', 'ling')

g <- data.frame(age,gender,weight,major)

g2 <- read.table('../../data/gender.txt', header=T)

g
g2
