-- CreateEnum
CREATE TYPE "Difficulty" AS ENUM ('FACILE', 'NORMAL', 'DIFFICILE');

-- CreateTable
CREATE TABLE "User" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "pseudo" TEXT NOT NULL,
    "passwordHash" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "User_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "Category" (
    "id" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "label" TEXT NOT NULL,
    "icon" TEXT NOT NULL,
    "color" TEXT NOT NULL,
    "order" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "Category_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "Challenge" (
    "id" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "attackType" TEXT NOT NULL,
    "difficulty" "Difficulty" NOT NULL DEFAULT 'NORMAL',
    "points" INTEGER NOT NULL,
    "categoryId" TEXT NOT NULL,
    "tagline" TEXT NOT NULL,
    "summary" TEXT NOT NULL,
    "subtypes" TEXT NOT NULL,
    "body" TEXT NOT NULL,
    "defense" TEXT NOT NULL,
    "hint" TEXT,
    "flagHash" TEXT NOT NULL,
    "playPath" TEXT,
    "order" INTEGER NOT NULL DEFAULT 0,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "Challenge_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "ChallengeProgress" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "challengeId" TEXT NOT NULL,
    "solved" BOOLEAN NOT NULL DEFAULT false,
    "solvedAt" TIMESTAMP(3),
    "hintUsed" BOOLEAN NOT NULL DEFAULT false,
    "hintUsedAt" TIMESTAMP(3),
    "pointsAwarded" INTEGER NOT NULL DEFAULT 0,
    "attempts" INTEGER NOT NULL DEFAULT 0,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "ChallengeProgress_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "ShopProduct" (
    "id" SERIAL NOT NULL,
    "name" TEXT NOT NULL,
    "price" INTEGER NOT NULL,
    "description" TEXT NOT NULL,

    CONSTRAINT "ShopProduct_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "ShopAccount" (
    "id" SERIAL NOT NULL,
    "username" TEXT NOT NULL,
    "password" TEXT NOT NULL,
    "isAdmin" BOOLEAN NOT NULL DEFAULT false,

    CONSTRAINT "ShopAccount_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "ShopSecret" (
    "id" SERIAL NOT NULL,
    "label" TEXT NOT NULL,
    "value" TEXT NOT NULL,

    CONSTRAINT "ShopSecret_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "BlindSku" (
    "id" SERIAL NOT NULL,
    "sku" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "available" BOOLEAN NOT NULL,
    "secretNote" TEXT,

    CONSTRAINT "BlindSku_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "CouponCode" (
    "id" SERIAL NOT NULL,
    "code" TEXT NOT NULL,
    "discount" INTEGER NOT NULL,
    "isSecret" BOOLEAN NOT NULL DEFAULT false,
    "secretNote" TEXT,

    CONSTRAINT "CouponCode_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "NosqlAccount" (
    "id" SERIAL NOT NULL,
    "username" TEXT NOT NULL,
    "password" TEXT NOT NULL,
    "isAdmin" BOOLEAN NOT NULL DEFAULT false,
    "adminNote" TEXT,

    CONSTRAINT "NosqlAccount_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "XssPetition" (
    "id" SERIAL NOT NULL,
    "title" TEXT NOT NULL,
    "body" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "XssPetition_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "XssLeak" (
    "id" SERIAL NOT NULL,
    "petitionId" INTEGER,
    "leakedValue" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "XssLeak_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "LfiVirtualFile" (
    "id" SERIAL NOT NULL,
    "challengeTag" TEXT NOT NULL,
    "logicalPath" TEXT NOT NULL,
    "content" TEXT NOT NULL,

    CONSTRAINT "LfiVirtualFile_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "IdorReceipt" (
    "id" SERIAL NOT NULL,
    "item" TEXT NOT NULL,
    "amount" INTEGER NOT NULL,
    "note" TEXT NOT NULL,

    CONSTRAINT "IdorReceipt_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "IdorAccount" (
    "id" TEXT NOT NULL,
    "displayName" TEXT NOT NULL,
    "username" TEXT NOT NULL,
    "passwordHash" TEXT NOT NULL,
    "dossier" TEXT NOT NULL,
    "isChancelier" BOOLEAN NOT NULL DEFAULT false,

    CONSTRAINT "IdorAccount_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "BruteforceAccount" (
    "id" SERIAL NOT NULL,
    "username" TEXT NOT NULL,
    "password" TEXT NOT NULL,
    "flagNote" TEXT NOT NULL,

    CONSTRAINT "BruteforceAccount_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "SessionDemoAccount" (
    "id" SERIAL NOT NULL,
    "username" TEXT NOT NULL,
    "password" TEXT NOT NULL,
    "role" TEXT NOT NULL DEFAULT 'user',
    "flagNote" TEXT NOT NULL,

    CONSTRAINT "SessionDemoAccount_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "User_email_key" ON "User"("email");

-- CreateIndex
CREATE UNIQUE INDEX "User_pseudo_key" ON "User"("pseudo");

-- CreateIndex
CREATE UNIQUE INDEX "Category_slug_key" ON "Category"("slug");

-- CreateIndex
CREATE UNIQUE INDEX "Challenge_slug_key" ON "Challenge"("slug");

-- CreateIndex
CREATE INDEX "Challenge_categoryId_idx" ON "Challenge"("categoryId");

-- CreateIndex
CREATE INDEX "ChallengeProgress_userId_idx" ON "ChallengeProgress"("userId");

-- CreateIndex
CREATE UNIQUE INDEX "ChallengeProgress_userId_challengeId_key" ON "ChallengeProgress"("userId", "challengeId");

-- CreateIndex
CREATE UNIQUE INDEX "ShopAccount_username_key" ON "ShopAccount"("username");

-- CreateIndex
CREATE UNIQUE INDEX "BlindSku_sku_key" ON "BlindSku"("sku");

-- CreateIndex
CREATE UNIQUE INDEX "CouponCode_code_key" ON "CouponCode"("code");

-- CreateIndex
CREATE UNIQUE INDEX "NosqlAccount_username_key" ON "NosqlAccount"("username");

-- CreateIndex
CREATE UNIQUE INDEX "LfiVirtualFile_challengeTag_logicalPath_key" ON "LfiVirtualFile"("challengeTag", "logicalPath");

-- CreateIndex
CREATE UNIQUE INDEX "IdorAccount_username_key" ON "IdorAccount"("username");

-- CreateIndex
CREATE UNIQUE INDEX "BruteforceAccount_username_key" ON "BruteforceAccount"("username");

-- CreateIndex
CREATE UNIQUE INDEX "SessionDemoAccount_username_key" ON "SessionDemoAccount"("username");

-- AddForeignKey
ALTER TABLE "Challenge" ADD CONSTRAINT "Challenge_categoryId_fkey" FOREIGN KEY ("categoryId") REFERENCES "Category"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "ChallengeProgress" ADD CONSTRAINT "ChallengeProgress_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "ChallengeProgress" ADD CONSTRAINT "ChallengeProgress_challengeId_fkey" FOREIGN KEY ("challengeId") REFERENCES "Challenge"("id") ON DELETE CASCADE ON UPDATE CASCADE;
