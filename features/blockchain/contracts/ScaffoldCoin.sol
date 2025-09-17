// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "./openzeppelin/token/ERC20/extensions/ERC20Capped.sol";
import "./openzeppelin/access/Ownable.sol";

contract ScaffoldCoin is ERC20Capped, Ownable {
    constructor()
        ERC20(unicode"Scaffold Coin 🪜", "SCAF")
        ERC20Capped(166464 * 10 ** 18)
    {
        // Ownable constructor automatically sets msg.sender as owner
        _mint(msg.sender, 166464 * 10 ** 18);
    }

    function mint(address to, uint256 amount) public onlyOwner {
        _mint(to, amount);
    }
}
