import { expect } from "chai";
import { ethers } from "hardhat";

describe("Example Contract", function () {
  it("should store and retrieve a value", async function () {
    const Example = await ethers.getContractFactory("Example");
    const example = await Example.deploy();
    await example.deployed();

    await example.setValue(42);
    expect(await example.value()).to.equal(42);
  });
});
